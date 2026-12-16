
package Rentspace.controller;

import Rentspace.dto.MatchRequest;
import Rentspace.service.AiService;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/ai")
public class AiController {

    private final AiService aiService;

    public AiController(AiService aiService) {
        this.aiService = aiService;
    }

    @PostMapping("/match")
    public Map<String, Object> match(@RequestBody MatchRequest request) {
        return aiService.match(request);
    }
}

