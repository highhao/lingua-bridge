package local.voice;
import local.voice.configuration.exception.ExceptionController;
import local.voice.controller.translation.SessionController;
import local.voice.worker.translation.SessionWorker;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.multipart;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

class SessionControllerTest {
    private MockMvc mvc;
    @BeforeEach void setup() {
        var worker = new SessionWorker();
        var events = new local.voice.worker.translation.SessionEventsWorker();
        var speech = org.mockito.Mockito.mock(local.voice.worker.translation.SpeechWorker.class);
        org.mockito.Mockito.when(speech.configuredLanguagePairs()).thenReturn(java.util.Set.of("zh-TW|en"));
        var catalog = new local.voice.worker.translation.LanguageCatalogWorker(speech);
        mvc = MockMvcBuilders.standaloneSetup(new SessionController(
                new local.voice.service.translation.CreateSessionService(worker, catalog),
                new local.voice.service.translation.ChangeLanguageService(worker, events, catalog),
                new local.voice.service.translation.CreateUtteranceService(worker),
                new local.voice.service.translation.CloseSessionService(worker),
                new local.voice.service.translation.TranslateAudioService(new local.voice.worker.translation.TranslateAudioWorker(worker, speech, catalog, events)),
                new local.voice.service.translation.SubscribeSessionEventsService(events)))
                .setControllerAdvice(new ExceptionController()).build();
    }
    @Test void createSessionWithSupportedLanguage() throws Exception {
        mvc.perform(post("/api/v1/sessions").contentType(MediaType.APPLICATION_JSON).content("{\"targetLanguage\":\"EN\"}"))
                .andExpect(status().isOk()).andExpect(jsonPath("$.success").value(true))
                .andExpect(jsonPath("$.data.targetLanguage").value("EN"));
    }
    @Test void unknownLanguageHasSafeError() throws Exception {
        mvc.perform(post("/api/v1/sessions").contentType(MediaType.APPLICATION_JSON).content("{\"targetLanguage\":\"INVALID\"}"))
                .andExpect(status().isBadRequest()).andExpect(jsonPath("$.code").value("SYS_002"));
    }

    @Test void emptyAudioIsRejected() throws Exception {
        var audio = new org.springframework.mock.web.MockMultipartFile("audio", "empty.wav", "audio/wav", new byte[0]);
        mvc.perform(multipart("/api/v1/sessions/{id}/translate", java.util.UUID.randomUUID()).file(audio))
                .andExpect(status().isBadRequest()).andExpect(jsonPath("$.code").value("SYS_002"));
    }

    @Test void definedButUnconfiguredLanguageCannotCreateSession() throws Exception {
        mvc.perform(post("/api/v1/sessions").contentType(MediaType.APPLICATION_JSON).content("{\"targetLanguage\":\"JA\"}"))
                .andExpect(status().isUnprocessableEntity()).andExpect(jsonPath("$.code").value("LANG_001"));
    }
}
