
package Rentspace.dto;

import java.util.List;

public record MatchRequest(
        String business_type,
        double budget_max,
        double area_min,
        double area_max,
        List<String> districts,
        List<String> required_features,
        Double min_power_kw,
        Integer limit
) {}

