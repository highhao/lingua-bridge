package local.voice;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@SpringBootTest
@AutoConfigureMockMvc
class SwaggerIntegrationTest {
    @Autowired
    private MockMvc mvc;
    @Test
    void swaggerSpecificationIncludesLiveApiAndSecurityScheme() throws Exception {
        mvc.perform(get("/v3/api-docs").header("Host", "127.0.0.1:8081"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.paths['/api/v1/bootstrap'].get.responses['403']").exists())
                .andExpect(jsonPath("$.paths['/api/v1/languages/gemini-directions'].get").exists())
                .andExpect(jsonPath("$.components.securitySchemes.localToken.name").value("X-Local-Token"));
    }

    @Test
    void publishesSuccessAndFailureResponses() throws Exception {
        mvc.perform(get("/v3/api-docs").header("Host", "127.0.0.1:8081"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.paths['/api/v1/languages/gemini-directions'].get.responses['403']").exists());
    }

    @Test
    void credentialIsNotCachedAndOnlyGetIsExempt() throws Exception {
        mvc.perform(get("/api/v1/bootstrap").header("Host", "127.0.0.1:8081"))
                .andExpect(status().isOk())
                .andExpect(org.springframework.test.web.servlet.result.MockMvcResultMatchers.header()
                        .string("Cache-Control", "no-store"))
                .andExpect(jsonPath("$.token").isNotEmpty());
        mvc.perform(org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post("/api/v1/bootstrap")
                .header("Host", "127.0.0.1:8081")).andExpect(status().isForbidden());
    }

    @Test
    void swaggerUiRedirectIsAvailableOnLocalHost() throws Exception {
        mvc.perform(get("/swagger-ui.html").header("Host", "127.0.0.1:8081"))
                .andExpect(status().is3xxRedirection());
    }
}
