package local.voice.service.translation;

import local.voice.worker.translation.SessionEventsWorker;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

@Service
@RequiredArgsConstructor
public class SubscribeSessionEventsService {
    private final SessionEventsWorker eventsWorker;

    public SseEmitter request() {
        return eventsWorker.subscribe();
    }
}
