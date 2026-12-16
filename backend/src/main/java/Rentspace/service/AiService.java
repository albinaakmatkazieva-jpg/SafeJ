
package Rentspace.service;

import Rentspace.dto.MatchRequest;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;

import java.util.Map;

@Service
public class AiService {

    private final RestClient restClient;

    public AiService(@Value("${ai.service.url}") String aiUrl) {
        this.restClient = RestClient.create(aiUrl);
    }

    public Map<String, Object> match(MatchRequest request) {
        return restClient.post()
                .uri("/match")
                .body(request)
                .retrieve()
                .body(new ParameterizedTypeReference<Map<String, Object>>() {});
    }
}
