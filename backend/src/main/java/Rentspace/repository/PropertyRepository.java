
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
    WHERE (COALESCE(:district, '') = '' OR LOWER(p.district) = LOWER(:district))
    AND p.price <= COALESCE(:maxPrice, p.price)
    AND p.area >= COALESCE(:minArea, p.area)
""")
    List<Property> findByFilters(
            @Param("district") String district,
            @Param("maxPrice") BigDecimal maxPrice,
            @Param("minArea") BigDecimal minArea
    );
}
