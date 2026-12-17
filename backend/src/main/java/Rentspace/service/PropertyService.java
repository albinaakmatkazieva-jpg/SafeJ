package Rentspace.service;

import Rentspace.entity.Property;
import Rentspace.repository.PropertyRepository;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

import java.math.BigDecimal;
import java.util.List;

@Service
public class PropertyService {

    private final PropertyRepository propertyRepository;

    public PropertyService(PropertyRepository propertyRepository) {
        this.propertyRepository = propertyRepository;
    }

//    public List<Property> getAllProperties() {
//        List<Property> properties = propertyRepository.findAll();
//
//        System.out.println("TOTAL PROPERTIES FROM DATABASE: " + properties.size());
//
//        return properties;
//    }

    public List<Property> getAllProperties() {
        System.out.println("DATABASE CHECK:");

        List<Property> properties = propertyRepository.findAll();

        System.out.println("TOTAL PROPERTIES: " + properties.size());

        if (!properties.isEmpty()) {
            System.out.println("FIRST PROPERTY: " + properties.get(0).getTitle());
        }

        return properties;
    }


    public Property saveProperty(Property property) {
        property.setId(null);
        property.setVerified(false);

        return propertyRepository.save(property);
    }


    public List<Property> searchProperties(
            String district,
            BigDecimal maxPrice,
            BigDecimal minArea
    ) {
        return propertyRepository.findByFilters(
                district,
                maxPrice,
                minArea
        );
    }

    public Property getPropertyById(Long id) {
        return propertyRepository.findById(id)
                .orElseThrow(() -> new ResponseStatusException(
                        HttpStatus.NOT_FOUND, "Property not found"
                ));
    }

    public Property updateProperty(Long id, Property updatedProperty) {
        Property property = getPropertyById(id);

        property.setTitle(updatedProperty.getTitle());
        property.setDescription(updatedProperty.getDescription());
        property.setPrice(updatedProperty.getPrice());
        property.setArea(updatedProperty.getArea());
        property.setDistrict(updatedProperty.getDistrict());
        property.setAddress(updatedProperty.getAddress());
        property.setPropertyType(updatedProperty.getPropertyType());
        property.setVerified(updatedProperty.isVerified());
        property.setImageUrl(updatedProperty.getImageUrl());

        return propertyRepository.save(property);
    }

    public void deleteProperty(Long id) {
        Property property = getPropertyById(id);
        propertyRepository.delete(property);
    }
}
