package local.voice;

import com.fasterxml.jackson.databind.ObjectMapper;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
class LocalApiIntegrationTest {
    private static final String HOST = "127.0.0.1:8081";
    private static final String TOKEN = "X-Local-Token";
    private static final String DIRECTIONS = "/api/v1/languages/gemini-directions";

    @Autowired private MockMvc mvc;
    @Autowired private ObjectMapper mapper;

    private String token() throws Exception {
        final var result = mvc.perform(get("/api/v1/bootstrap").header("Host", HOST))
                .andExpect(status().isOk())
                .andExpect(header().string("Cache-Control", "no-store"))
                .andReturn();
        return mapper.readTree(result.getResponse().getContentAsString()).required("token").asText();
    }

    @Test
    void authorizedClientReceivesBothDirections() throws Exception {
        mvc.perform(get(DIRECTIONS).header("Host", HOST).header(TOKEN, token()))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data[*].id", org.hamcrest.Matchers.containsInAnyOrder("INBOUND", "OUTBOUND")));
    }

    @Test
    void rejectsInvalidToken() throws Exception {
        mvc.perform(get(DIRECTIONS).header("Host", HOST).header(TOKEN, "invalid"))
                .andExpect(status().isForbidden());
    }

    @Test
    void rejectsUntrustedOriginEvenWithValidToken() throws Exception {
        mvc.perform(get(DIRECTIONS).header("Host", HOST).header(TOKEN, token())
                        .header("Origin", "https://example.invalid"))
                .andExpect(status().isForbidden());
    }

    @Test
    void missingAudioReturnsStandardError() throws Exception {
        mvc.perform(multipart("/api/v1/sessions/{id}/translate", UUID.randomUUID())
                        .header("Host", HOST).header(TOKEN, token()))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.code").value("SYS_002"));
    }

    @Test
    void unknownSessionCannotCreateUtterance() throws Exception {
        mvc.perform(post("/api/v1/sessions/{id}/utterances", UUID.randomUUID())
                        .header("Host", HOST).header(TOKEN, token()))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.code").value("SESSION_001"));
    }
}
