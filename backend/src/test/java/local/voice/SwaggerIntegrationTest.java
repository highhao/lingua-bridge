package local.voice;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.context.ApplicationContext;
import local.voice.worker.translation.SessionWorker;
import static org.junit.jupiter.api.Assertions.assertSame;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@SpringBootTest
@AutoConfigureMockMvc
class SwaggerIntegrationTest {
    @Autowired
    private MockMvc mvc;
    @Autowired
    private ApplicationContext context;

    @Test
    void swaggerSpecificationIncludesSessionApiAndSecurityScheme() throws Exception {
        mvc.perform(get("/v3/api-docs").header("Host", "127.0.0.1:8081"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.paths['/api/v1/sessions'].post").exists())
                .andExpect(jsonPath("$.paths['/api/v1/languages'].get").exists())
                .andExpect(jsonPath("$.paths['/api/v1/languages/gemini-directions'].get").exists())
                .andExpect(jsonPath("$.components.securitySchemes.localToken.name").value("X-Local-Token"));
    }

    @Test
    void publishesSuccessAndFailureResponses() throws Exception {
        mvc.perform(get("/v3/api-docs").header("Host", "127.0.0.1:8081"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.paths['/api/v1/languages/gemini-directions'].get.responses['403']").exists())
                .andExpect(jsonPath("$.paths['/api/v1/sessions'].post.responses['409']").exists())
                .andExpect(jsonPath("$.paths['/api/v1/sessions/{id}/translate'].post.responses['200']").exists())
                .andExpect(jsonPath("$.paths['/api/v1/sessions/{id}/translate'].post.responses['413']").exists());
    }

    @Test
    void sessionWorkerUsesSpringSingletonScope() {
        assertSame(context.getBean(SessionWorker.class), context.getBean(SessionWorker.class));
    }

    @Test
    void swaggerUiRedirectIsAvailableOnLocalHost() throws Exception {
        mvc.perform(get("/swagger-ui.html").header("Host", "127.0.0.1:8081"))
                .andExpect(status().is3xxRedirection());
    }
}
