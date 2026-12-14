package local.voice.worker.translation;

import java.util.UUID;

import local.voice.enums.TargetLanguage;
import local.voice.enums.ErrorCodeEnum;
import local.voice.base.exception.BusinessException;
import local.voice.controller.translation.dto.SessionDto;
import local.voice.controller.translation.dto.UtteranceDto;
import org.springframework.stereotype.Component;

/**
 * Single local session. Submitted utterances retain the language active at creation.
 */
@Component
public class SessionWorker {
    private UUID sessionId;
    private TargetLanguage target;

    public synchronized SessionDto create(final TargetLanguage language) {
        if (sessionId != null) {
            throw new BusinessException(ErrorCodeEnum.CONFLICT);
        }
        sessionId = UUID.randomUUID();
        target = language;
        return new SessionDto(sessionId, target);
    }

    public synchronized SessionDto change(final UUID id, final TargetLanguage language) {
        requireSession(id);
        target = language;
        return new SessionDto(sessionId, target);
    }

    public synchronized UtteranceDto begin(final UUID id) {
        requireSession(id);
        return new UtteranceDto(UUID.randomUUID(), id, target);
    }

    public synchronized void close(UUID id) {
        requireSession(id);
        sessionId = null;
        target = null;
    }

    private void requireSession(UUID id) {
        if (sessionId == null || !sessionId.equals(id)) {
            throw new BusinessException(ErrorCodeEnum.NOT_FOUND);
        }
    }
}
