package local.voice;
import local.voice.enums.TargetLanguage;
import local.voice.worker.translation.SessionWorker;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
class SessionWorkerTest {
    @Test void languageChangeAffectsNextUtterance() {
        var worker = new SessionWorker(); var session = worker.create(TargetLanguage.EN);
        var first = worker.begin(session.id()); worker.change(session.id(), TargetLanguage.JA);
        assertEquals(TargetLanguage.EN, first.targetLanguage());
        assertEquals(TargetLanguage.JA, worker.begin(session.id()).targetLanguage());
    }
    @Test void invalidSessionCannotCreateUtterance() {
        var worker = new SessionWorker();
        assertThrows(local.voice.base.exception.BusinessException.class, () -> worker.begin(java.util.UUID.randomUUID()));
    }
}
