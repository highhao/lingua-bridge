package local.voice.worker.translation;

import java.io.IOException;
import java.util.concurrent.CopyOnWriteArrayList;

import org.springframework.stereotype.Component;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

/**
 * Bounded listeners for the single local demo session.
 */
@Component
public class SessionEventsWorker {
    private final CopyOnWriteArrayList<SseEmitter> clients = new CopyOnWriteArrayList<>();

    public synchronized SseEmitter subscribe() {
        if (clients.size() >= 5) {
            throw new IllegalStateException("too many listeners");
        }
        SseEmitter emitter = new SseEmitter(30 * 60_000L);
        clients.add(emitter);
        emitter.onCompletion(() -> clients.remove(emitter));
        emitter.onTimeout(() -> clients.remove(emitter));
        emitter.onError(error -> clients.remove(emitter));
        send(emitter, "ready", "connected");
        return emitter;
    }

    public void publish(String event, Object data) {
        for (SseEmitter emitter : clients) {
            send(emitter, event, data);
        }
    }

    private void send(SseEmitter emitter, String event, Object data) {
        try {
            emitter.send(SseEmitter.event().name(event).data(data));
        } catch (IOException | IllegalStateException ex) {
            clients.remove(emitter);
            emitter.complete();
        }
    }
}
