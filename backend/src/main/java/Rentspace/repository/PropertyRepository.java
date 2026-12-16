
package Rentspace.repository;

import Rentspace.entity.Property;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.math.BigDecimal;
import java.util.List;

public interface PropertyRepository extends JpaRepository<Property, Long> {

    @Query("""
        SELECT p FROM Property p
        WHERE (:district IS NULL OR LOWER(p.district) = LOWER(:district))
        AND (:maxPrice IS NULL OR p.price <= :maxPrice)
        AND (:minArea IS NULL OR p.area >= :minArea)
    """)
    List<Property> findByFilters(
            @Param("district") String district,
            @Param("maxPrice") BigDecimal maxPrice,
            @Param("minArea") BigDecimal minArea
    );
}
