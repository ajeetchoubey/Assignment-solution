"""
Problem: Maximize cargo volume loaded into ship tanks
Constraints: 
1. Each tank can only hold cargo (or part of cargo) from a single ID
2. Cargo splitting allowed across multiple tanks
3. Maximize total loaded volume

Algorithm: Greedy heuristic with tank-filling priority
- Process tanks in descending order of capacity (largest first)
- For each tank, prefer cargo that can fill it completely
- If no complete fill possible, use largest available cargo
- Re-sort cargo list after each assignment to maintain order

Time Complexity: O(m + n * log n) where m=tanks, n=cargos
Space Complexity: O(n + m) for storage structures

"""

# INPUT DATA: Problem-specific cargo volumes and tank capacities
cargos = {
    'C1': 1234,   # Cargo IDs mapped to their cubic volumes
    'C2': 4352,
    'C3': 3321,
    'C4': 2456,
    'C5': 5123,
    'C6': 1879,
    'C7': 4987,
    'C8': 2050,
    'C9': 3678,
    'C10': 5432
}

tanks = {
    'T1': 3034,   # Tank IDs mapped to their cubic capacities
    'T2': 2952,
    'T3': 3010,
    'T4': 4532,
    'T5': 3876,
    'T6': 6050,   # Largest tank capacity
    'T7': 2500,
    'T8': 4000,
    'T9': 2010    # Smallest tank capacity
}

# ALGORITHM INITIALIZATION
# Strategy: Process tanks by decreasing capacity to prioritize efficient space usage
# Sort tanks by capacity descending (T6:6050 → T9:2010)
sorted_tanks = sorted(tanks.items(), key=lambda x: x[1], reverse=True)

# Convert cargos to mutable list format [cargo_id, remaining_volume]
# Initially sorted by volume descending for prioritization (C10:5432 → C1:1234)
cargo_list = [[cargo_id, volume] for cargo_id, volume in cargos.items()]
cargo_list.sort(key=lambda x: x[1], reverse=True)

# TRACKING VARIABLES
assignment = {}          # tank_id -> (assigned_cargo_id, volume_loaded)
total_loaded = 0         # Sum of all cargo volumes successfully loaded
unused_tank_capacity = 0 # Total capacity wasted across all tanks

# MAIN ALGORITHM: Greedy Tank Assignment
# Process each tank in descending order of capacity (largest → smallest)
for tank_id, tank_capacity in sorted_tanks:
    found = False
    
    # PHASE 1: Search for cargo that can COMPLETELY fill this tank
    # Iterate through available cargos (maintained in descending volume order)
    for i in range(len(cargo_list)):
        cargo_id, cargo_volume = cargo_list[i]
        
        # Check if this cargo has enough volume to fill tank completely
        if cargo_volume >= tank_capacity:
            # COMPLETE FILL: Assign full tank capacity to this cargo
            assignment[tank_id] = (cargo_id, tank_capacity)
            total_loaded += tank_capacity
            
            # Update cargo's remaining volume after assignment
            new_volume = cargo_volume - tank_capacity
            if new_volume > 0:
                # Cargo still has volume left - update in place
                cargo_list[i][1] = new_volume
                # Re-sort to maintain descending order (critical for next iterations)
                cargo_list.sort(key=lambda x: x[1], reverse=True)
            else:
                # Cargo completely exhausted - remove from available list
                cargo_list.pop(i)
            
            found = True
            break  # Move to next tank
    
    # PHASE 2: If no complete fill possible, use largest available cargo
    if not found:
        if cargo_list:  # Check if any cargo remains
            # Take the largest remaining cargo (index 0 due to sorted order)
            cargo_id, cargo_volume = cargo_list[0]
            assignment[tank_id] = (cargo_id, cargo_volume)
            total_loaded += cargo_volume
            
            # This creates unused capacity since cargo < tank_capacity
            unused_tank_capacity += tank_capacity - cargo_volume
            
            # Remove exhausted cargo from available list
            cargo_list.pop(0)
        else:
            # No cargo available - tank remains completely empty
            assignment[tank_id] = (None, 0)
            unused_tank_capacity += tank_capacity

# POST-PROCESSING: Calculate metrics and remaining resources
remaining_cargo_volume = sum(volume for _, volume in cargo_list)

# ========================
# RESULTS OUTPUT SECTION
# ========================

print("CARGO LOADING OPTIMIZATION RESULTS")
print("=" * 40)
print("\nTank assignments:")
for tank_id, (cargo_id, volume_loaded) in assignment.items():
    tank_cap = tanks[tank_id]
    if cargo_id:
        efficiency = (volume_loaded / tank_cap) * 100
        print(f"{tank_id} (capacity: {tank_cap:>4}) ← {cargo_id} loading {volume_loaded:>4} units ({efficiency:5.1f}% filled)")
    else:
        print(f"{tank_id} (capacity: {tank_cap:>4}) ← EMPTY (0.0% filled)")

# PERFORMANCE METRICS
print(f"\n PERFORMANCE SUMMARY:")
print(f"   Total loaded cargo volume: {total_loaded:>5} cubic units")
print(f"   Total tank capacity:       {sum(tanks.values()):>5} cubic units")
print(f"   Loading efficiency:        {(total_loaded/sum(tanks.values()))*100:5.1f}%")
print(f"   Unused tank capacity:      {unused_tank_capacity:>5} cubic units")
print(f"   Remaining cargo volume:    {remaining_cargo_volume:>5} cubic units")

# ===============================
# CONSTRAINT VERIFICATION SECTION
# ===============================

print("\n CONSTRAINT VERIFICATION:")

# CONSTRAINT 1: Each tank contains only one cargo type
print("   ✓ Single cargo per tank constraint:")
for tank_id, (cargo_id, volume_loaded) in assignment.items():
    if cargo_id is None:
        print(f"      {tank_id}: No cargo assigned (compliant)")
    else:
        print(f"      {tank_id}: Only {cargo_id} with {volume_loaded} units (compliant)")

# CONSTRAINT 2: No cargo exceeds its original volume (split tracking)
print("\n   ✓ Cargo volume constraint verification:")
cargo_used = {}  # Track total usage per cargo across all tanks
for cargo_id in cargos:
    cargo_used[cargo_id] = 0

# Sum up usage across all tank assignments
for tank_id, (cargo_id, volume_loaded) in assignment.items():
    if cargo_id is not None:
        cargo_used[cargo_id] += volume_loaded

# Verify no over-allocation occurred
print("      Cargo usage vs original volume:")
constraint_violations = 0
for cargo_id in cargos:
    original = cargos[cargo_id]
    used = cargo_used[cargo_id]
    unused = original - used
    
    if used > original:
        print(f"       {cargo_id}: used {used} > original {original} (VIOLATION!)")
        constraint_violations += 1
    elif used == original:
        print(f"      ✓ {cargo_id}: used {used} = original {original} (fully utilized)")
    else:
        print(f"      ✓ {cargo_id}: used {used} < original {original} ({unused} units remaining)")

if constraint_violations == 0:
    print(f"\n ALL CONSTRAINTS SATISFIED - Solution is valid!")
    print(f"   Algorithm successfully loaded {total_loaded} cubic units")
    print(f"   This represents {(total_loaded/sum(tanks.values()))*100:.1f}% tank utilization")
else:
    print(f"\n {constraint_violations} constraint violation(s) detected!")