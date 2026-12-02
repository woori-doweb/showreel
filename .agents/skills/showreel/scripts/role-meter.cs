using System;
using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.Text;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;

namespace Showreel
{
    public static class RoleMeter
    {
        // Codex's turn events are small. Bound memory even if a tool reports a huge item.
        private const int MaxLineBytes = 64 * 1024;
        private const int DrainGraceMs = 5000;

        public sealed class Usage
        {
            public long input_tokens { get; }
            public long cached_input_tokens { get; }
            public long output_tokens { get; }

            internal Usage(long input, long cached, long output)
            {
                input_tokens = input;
                cached_input_tokens = cached;
                output_tokens = output;
            }
        }

        public sealed class RunResult
        {
            public int ExitCode { get; }
            public long WallMs { get; }
            public Usage Usage { get; }

            internal RunResult(int exitCode, long wallMs, Usage usage)
            {
                ExitCode = exitCode;
                WallMs = wallMs;
                Usage = usage;
            }
        }

        private sealed class Receipt
        {
            private bool terminal;
            internal Usage Result { get; private set; }

            internal void Consume(ReadOnlyMemory<byte> line)
            {
                if (terminal) return;
                try
                {
                    using (var doc = JsonDocument.Parse(line))
                    {
                        var root = doc.RootElement;
                        if (!SingleProperty(root, "type", out var type) || type.ValueKind != JsonValueKind.String)
                            return;
                        if (type.ValueEquals("turn.failed")) { terminal = true; return; }
                        if (!type.ValueEquals("turn.completed")) return;
                        if (!SingleProperty(root, "usage", out var usage) ||
                            !TokenCount(usage, "input_tokens", out long i) ||
                            !TokenCount(usage, "cached_input_tokens", out long c) ||
                            !TokenCount(usage, "output_tokens", out long o) || c > i) return;

                        // A fresh codex exec runs one top-level turn; Codex 0.163.0 emits
                        // the already-aggregated thread total and shuts down on completion.
                        // Never add another completion or an item's usage to that total.
                        terminal = true;
                        Result = new Usage(i, c, o);
                    }
                }
                catch (JsonException) { /* Invalid line: never log its text or parse error. */ }
                catch (InvalidOperationException) { /* E.g. invalid UTF-8 in a JSON property. */ }
            }
        }

        private static bool SingleProperty(JsonElement obj, string name, out JsonElement result)
        {
            result = default(JsonElement);
            if (obj.ValueKind != JsonValueKind.Object) return false;
            bool found = false;
            foreach (var property in obj.EnumerateObject())
            {
                if (!property.NameEquals(name)) continue;
                if (found) return false;
                result = property.Value;
                found = true;
            }
            return found;
        }

        private static bool TokenCount(JsonElement obj, string name, out long count)
        {
            count = 0;
            return SingleProperty(obj, name, out var field) && field.ValueKind == JsonValueKind.Number &&
                field.TryGetInt64(out count) && count >= 0;
        }

        public static async Task<Usage> ReadAsync(Stream stdout, CancellationToken cancellationToken)
        {
            var receipt = new Receipt();
            var chunk = new byte[8192];
            var line = new byte[MaxLineBytes];
            int length = 0;
            bool oversized = false;
            try
            {
                int read;
                while ((read = await stdout.ReadAsync(chunk, 0, chunk.Length, cancellationToken).ConfigureAwait(false)) != 0)
                {
                    int offset = 0;
                    while (offset < read)
                    {
                        int eol = Array.IndexOf(chunk, (byte)'\n', offset, read - offset);
                        int end = eol < 0 ? read : eol;
                        int count = end - offset;
                        if (count > line.Length - length) oversized = true;
                        if (!oversized)
                        {
                            Buffer.BlockCopy(chunk, offset, line, length, count);
                            length += count;
                        }
                        if (eol < 0) break;
                        if (!oversized && length > 0) receipt.Consume(new ReadOnlyMemory<byte>(line, 0, length));
                        length = 0;
                        oversized = false;
                        offset = eol + 1;
                    }
                }
                if (!oversized && length > 0) receipt.Consume(new ReadOnlyMemory<byte>(line, 0, length));
                return receipt.Result;
            }
            catch (IOException) { return null; }
            catch (ObjectDisposedException) { return null; }
            catch (OperationCanceledException) { return null; }
        }

        private static async Task<bool> SendAsync(Stream stdin, string prompt, CancellationToken cancellationToken)
        {
            byte[] bytes = Encoding.UTF8.GetBytes(prompt);
            try
            {
                await stdin.WriteAsync(bytes, 0, bytes.Length, cancellationToken).ConfigureAwait(false);
                await stdin.FlushAsync(cancellationToken).ConfigureAwait(false);
                return true;
            }
            catch (IOException) { return false; }
            catch (ObjectDisposedException) { return false; }
            catch (OperationCanceledException) { return false; }
            finally
            {
                Array.Clear(bytes, 0, bytes.Length);
                try { stdin.Dispose(); }
                catch (IOException) { }
            }
        }

        private static async Task DiscardAsync(Stream stderr, CancellationToken cancellationToken)
        {
            try { await stderr.CopyToAsync(Stream.Null, 81920, cancellationToken).ConfigureAwait(false); }
            catch (IOException) { }
            catch (ObjectDisposedException) { }
            catch (OperationCanceledException) { }
        }

        public static async Task<RunResult> RunAsync(ProcessStartInfo startInfo, string prompt, int timeoutMs)
        {
            using (var process = new Process { StartInfo = startInfo })
            using (var deadline = new CancellationTokenSource())
            using (var drains = new CancellationTokenSource())
            {
                var watch = Stopwatch.StartNew();
                deadline.CancelAfter(timeoutMs);
                if (!process.Start()) throw new InvalidOperationException("Could not start Codex.");
                using (var stdout = process.StandardOutput.BaseStream)
                using (var stderr = process.StandardError.BaseStream)
                {
                    var usageTask = ReadAsync(stdout, drains.Token);
                    var errorTask = DiscardAsync(stderr, drains.Token);
                    var stdinTask = SendAsync(process.StandardInput.BaseStream, prompt, deadline.Token);
                    int code;
                    try
                    {
                        await process.WaitForExitAsync(deadline.Token).ConfigureAwait(false);
                        code = process.ExitCode;
                    }
                    catch (OperationCanceledException)
                    {
                        watch.Stop();
                        code = 124;
                        // A child that never reads stdin must still be subject to the timeout.
                        try { process.Kill(true); }
                        catch (InvalidOperationException) { }
                        catch (Win32Exception) { }
                    }
                    watch.Stop();
                    var allIo = Task.WhenAll(usageTask, errorTask, stdinTask);
                    // Never wait indefinitely for inherited pipes held by a subprocess.
                    if (await Task.WhenAny(allIo, Task.Delay(DrainGraceMs)).ConfigureAwait(false) != allIo)
                        drains.Cancel();
                    if (code == 0 && (stdinTask.Status != TaskStatus.RanToCompletion || !stdinTask.Result))
                        code = 1;
                    return new RunResult(code, watch.ElapsedMilliseconds,
                        usageTask.Status == TaskStatus.RanToCompletion ? usageTask.Result : null);
                }
            }
        }
    }
}
