package local.voice;

import com.fasterxml.jackson.databind.ObjectMapper;
import java.nio.charset.StandardCharsets;
import java.util.Set;
import local.voice.worker.translation.SpeechProcessRunner;
import local.voice.worker.translation.SpeechWorker;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

class SpeechWorkerTest {
    @Test
    void configuredPairsAreReadFromWorkerResponse() throws Exception {
        final var runner = mock(SpeechProcessRunner.class);
        when(runner.configured()).thenReturn(true);
        when(runner.run(isNull(), anyInt(), anyLong(), eq("--capabilities")))
                .thenReturn("{\"pairs\":[{\"source\":\"zh-TW\",\"target\":\"en\"}]}".getBytes(StandardCharsets.UTF_8));
        final var worker = new SpeechWorker(new ObjectMapper(), runner);

        assertEquals(Set.of("zh-TW|en"), worker.configuredLanguagePairs());
    }

    @Test
    void interruptedCapabilityCheckRestoresInterruptFlag() throws Exception {
        final var runner = mock(SpeechProcessRunner.class);
        when(runner.configured()).thenReturn(true);
        when(runner.run(isNull(), anyInt(), anyLong(), eq("--capabilities")))
                .thenThrow(new InterruptedException());
        final var worker = new SpeechWorker(new ObjectMapper(), runner);

        try {
            assertTrue(worker.configuredLanguagePairs().isEmpty());
            assertTrue(Thread.currentThread().isInterrupted());
        } finally {
            Thread.interrupted();
        }
    }
}
