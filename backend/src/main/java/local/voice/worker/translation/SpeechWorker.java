package local.voice.worker.translation;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.IOException;
import java.util.Base64;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import local.voice.enums.TargetLanguage;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

/** Converts local speech requests and capability responses without logging audio. */
@Component
@RequiredArgsConstructor
public class SpeechWorker {
    private static final int MAX_RESULT_BYTES = 65_536;
    private static final int MAX_CAPABILITY_BYTES = 4_096;
    private static final long TRANSLATE_TIMEOUT_SECONDS = 120;
    private static final long CAPABILITY_TIMEOUT_SECONDS = 5;

    private final ObjectMapper mapper;
    private final SpeechProcessRunner processRunner;

    public SpeechResult translate(final byte[] audio, final TargetLanguage target)
            throws IOException, InterruptedException {
        final var request = Map.of(
                "audio", Base64.getEncoder().encodeToString(audio),
                "source", target.getSource().getCode(),
                "target", target.getCode()
        );
        final byte[] input = mapper.writeValueAsBytes(request);
        final byte[] result = processRunner.run(input, MAX_RESULT_BYTES, TRANSLATE_TIMEOUT_SECONDS);
        return mapper.readValue(result, SpeechResult.class);
    }

    /** Configuration checks do not imply that model inference has been verified. */
    public Set<String> configuredLanguagePairs() {
        if (!processRunner.configured()) {
            return Set.of();
        }
        try {
            final byte[] result = processRunner.run(null, MAX_CAPABILITY_BYTES, CAPABILITY_TIMEOUT_SECONDS, "--capabilities");
            return parseLanguagePairs(mapper.readTree(result));
        } catch (IOException error) {
            return Set.of();
        } catch (InterruptedException error) {
            Thread.currentThread().interrupt();
            return Set.of();
        }
    }

    private Set<String> parseLanguagePairs(final JsonNode result) {
        if (result == null || !result.path("pairs").isArray()) {
            return Set.of();
        }
        final Set<String> pairs = new HashSet<>();
        result.path("pairs").forEach(pair -> pairs.add(pair.path("source").asText() + "|" + pair.path("target").asText()));
        return Set.copyOf(pairs);
    }

    public record SpeechResult(String sourceText, String translatedText) {
    }
}
