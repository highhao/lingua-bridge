package local.voice.service.translation;

import java.util.UUID;

import local.voice.base.service.BaseService;
import local.voice.worker.translation.SessionWorker;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class CloseSessionService extends BaseService<UUID, Void> {
    private final SessionWorker sessionWorker;

    @Override
    protected Void processData(final UUID id) {
        sessionWorker.close(id);
        return null;
    }
}
