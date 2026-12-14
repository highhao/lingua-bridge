package local.voice.service.translation;

import java.util.Arrays;
import java.util.List;

import local.voice.base.service.BaseService;
import local.voice.controller.translation.dto.GeminiDirectionDto;
import local.voice.enums.GeminiDirection;
import org.springframework.stereotype.Service;

@Service
public class GetGeminiDirectionsService extends BaseService<Void, List<GeminiDirectionDto>> {
    @Override
    protected List<GeminiDirectionDto> processData(final Void input) {
        return Arrays.stream(GeminiDirection.values())
                .map(direction -> new GeminiDirectionDto(direction, direction.getDisplayName(), direction.getTargetLanguage().getCode()))
                .toList();
    }
}
