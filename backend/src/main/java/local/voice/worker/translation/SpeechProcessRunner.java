package local.voice.worker.translation;

import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/**
 * Runs a configured local speech process with bounded output and lifetime.
 */
@Component
public class SpeechProcessRunner {
    private final String python;
    private final String script;

    public SpeechProcessRunner(@Value("${voice.python:}") final String python,
                               @Value("${voice.script:}") final String script) {
        this.python = python;
        this.script = script;
    }

    public boolean configured() {
        return !python.isBlank() && !script.isBlank();
    }

    public byte[] run(final byte[] input, final int maxBytes, final long timeoutSeconds,
                      final String... arguments) throws IOException, InterruptedException {
        if (!configured()) {
            throw new IOException("worker not configured");
        }
        final List<String> command = new ArrayList<>(List.of(python, script));
        command.addAll(List.of(arguments));
        final Process process = new ProcessBuilder(command).redirectError(ProcessBuilder.Redirect.DISCARD).start();
        try {
            final CompletableFuture<byte[]> output = CompletableFuture.supplyAsync(() -> readOutput(process, maxBytes));
            try (var stream = process.getOutputStream()) {
                if (input != null) {
                    stream.write(input);
                }
            }
            if (!process.waitFor(timeoutSeconds, TimeUnit.SECONDS)) {
                throw new IOException("worker timeout");
            }
            final byte[] bytes = awaitOutput(output);
            if (process.exitValue() != 0 || bytes.length > maxBytes) {
                throw new IOException("worker failed or output exceeded limit");
            }
            return bytes;
        } finally {
            if (process.isAlive()) {
                process.destroyForcibly();
            }
        }
    }

    private byte[] readOutput(final Process process, final int maxBytes) {
        try {
            return process.getInputStream().readNBytes(maxBytes + 1);
        } catch (IOException error) {
            throw new IllegalStateException("worker output unavailable", error);
        }
    }

    private byte[] awaitOutput(final CompletableFuture<byte[]> output) throws IOException, InterruptedException {
        try {
            return output.get(2, TimeUnit.SECONDS);
        } catch (ExecutionException | TimeoutException error) {
            throw new IOException("worker output unavailable", error);
        }
    }
}
