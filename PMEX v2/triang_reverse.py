from sbox_research import (
    generate_power_sbox,
    generate_triangular_sbox,
    analyze_extended,
)

reference = generate_power_sbox(254)
triangular = generate_triangular_sbox()

print("Inverse reference:")
print(analyze_extended(reference))

print("\nTriangular construction:")
print(analyze_extended(triangular))