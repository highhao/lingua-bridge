package local.voice;

import com.fasterxml.jackson.databind.ObjectMapper;
import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.mock.web.MockMultipartFile;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.web.servlet.MockMvc;
import static org.junit.jupiter.api.Assumptions.assumeTrue;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
class RealSpeechIntegrationTest {
    private static final Path SEPARATED = Path.of("").toAbsolutePath().getParent();
    private static final Path PYTHON = SEPARATED.getParent().resolve("mvp/.venv/Scripts/python.exe");
    private static final Path SCRIPT = SEPARATED.resolve("speech-worker/process_audio.py");
    private static final Path SAMPLE = SEPARATED.resolve("sample-test.wav");
    @Autowired private MockMvc mvc;
    @Autowired private ObjectMapper mapper;

    @DynamicPropertySource
    static void settings(final DynamicPropertyRegistry registry) {
        registry.add("voice.python", () -> PYTHON.toString());
        registry.add("voice.script", () -> SCRIPT.toString());
    }

    @Test
    void translatesSyntheticChineseWavViaApi() throws Exception {
        assumeTrue(Files.exists(PYTHON) && Files.exists(SAMPLE), "local Python or synthetic sample missing");
        final String bootstrap = mvc.perform(get("/api/v1/bootstrap").header("Host", "127.0.0.1:8081"))
                .andExpect(status().isOk()).andReturn().getResponse().getContentAsString();
        final String token = mapper.readTree(bootstrap).get("token").asText();
        mvc.perform(get("/api/v1/languages").header("Host", "127.0.0.1:8081").header("X-Local-Token", token))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.targetLanguages[0].id").value("EN"))
                .andExpect(jsonPath("$.data.targetLanguages[0].available").value(true))
                .andExpect(jsonPath("$.data.targetLanguages[1].id").value("JA"))
                .andExpect(jsonPath("$.data.targetLanguages[1].available").value(false));
        final String created = mvc.perform(post("/api/v1/sessions").header("Host", "127.0.0.1:8081")
                        .header("X-Local-Token", token).contentType("application/json").content("{\"targetLanguage\":\"EN\"}"))
                .andExpect(status().isOk()).andReturn().getResponse().getContentAsString();
        final String id = mapper.readTree(created).path("data").path("id").asText();
        final var wav = new MockMultipartFile("audio", "sample.wav", "audio/wav", Files.readAllBytes(SAMPLE));
        mvc.perform(multipart("/api/v1/sessions/{id}/translate", id).file(wav)
                        .header("Host", "127.0.0.1:8081").header("X-Local-Token", token))
                .andExpect(status().isOk()).andExpect(jsonPath("$.data.sourceText").isNotEmpty())
                .andExpect(jsonPath("$.data.translatedText").isNotEmpty());
    }
}
