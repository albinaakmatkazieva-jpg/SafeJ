
package Rentspace.controller;

import Rentspace.entity.Property;
import Rentspace.service.PropertyService;
import org.springframework.web.bind.annotation.*;
import jakarta.validation.Valid;

import java.math.BigDecimal;
import java.util.List;

@RestController
@RequestMapping("/api/properties")
public class PropertyController {

    private final PropertyService propertyService;

    public PropertyController(PropertyService propertyService) {
        this.propertyService = propertyService;
    }

    @GetMapping
    public List<Property> getAllProperties() {
        return propertyService.getAllProperties();
    }

    @PostMapping
    public Property createProperty(@Valid @RequestBody Property property) {
        return propertyService.saveProperty(property);
    }

    @GetMapping("/search")
    public List<Property> searchProperties(
            @RequestParam(required = false) String district,
            @RequestParam(required = false) BigDecimal maxPrice,
            @RequestParam(required = false) BigDecimal minArea
    ) {
        return propertyService.searchProperties(
                district,
                maxPrice,
                minArea
        );
    }

    @GetMapping("/{id}")
    public Property getPropertyById(@PathVariable Long id) {
        return propertyService.getPropertyById(id);
    }
}
