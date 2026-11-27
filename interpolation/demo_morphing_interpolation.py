"""
Demonstration: Airfoil Interpolation for Morphing Wing Study
Shows how to interpolate between NASA SC(2)-0714, NASA LS(1)-0413, and NACA 23012

This script demonstrates:
1. Loading airfoil coordinate files
2. Creating smooth interpolations
3. Validating aerodynamic smoothness
4. Exporting data for XFOIL/MATLAB integration
"""

import numpy as np
import matplotlib.pyplot as plt
from airfoil_interpolation import AirfoilInterpolator, validate_interpolation_smoothness


def create_sample_airfoil(name: str = 'NACA0012') -> np.ndarray:
    """
    Create sample airfoil coordinates (NACA 4-digit series for demonstration).
    
    In your actual use, replace this with:
    coords = np.loadtxt('NASA_SC2_0714.dat')
    """
    if name == 'NACA0012':
        # Symmetric airfoil (zero camber, 12% thickness)
        x = np.linspace(0, 1, 100)
        t = 0.12  # 12% thickness
        
        # NACA 4-digit thickness distribution
        yt = 5 * t * (0.2969*np.sqrt(x) - 0.1260*x - 0.3516*x**2 + 
                      0.2843*x**3 - 0.1015*x**4)
        
        # Upper surface
        x_upper = x
        y_upper = yt
        
        # Lower surface
        x_lower = x[::-1]
        y_lower = -yt[::-1]
        
        coords = np.column_stack([
            np.concatenate([x_upper, x_lower]),
            np.concatenate([y_upper, y_lower])
        ])
        
    elif name == 'NACA2412':
        # Cambered airfoil (2% camber at 40% chord, 12% thickness)
        x = np.linspace(0, 1, 100)
        
        m = 0.02  # maximum camber
        p = 0.4   # location of maximum camber
        t = 0.12  # thickness
        
        # Camber line
        yc = np.where(x < p,
                     m * x / p**2 * (2*p - x),
                     m * (1-x) / (1-p)**2 * (1 + x - 2*p))
        
        # Thickness distribution
        yt = 5 * t * (0.2969*np.sqrt(x) - 0.1260*x - 0.3516*x**2 + 
                      0.2843*x**3 - 0.1015*x**4)
        
        # Camber line slope
        dyc_dx = np.where(x < p,
                         2*m / p**2 * (p - x),
                         2*m / (1-p)**2 * (p - x))
        
        theta = np.arctan(dyc_dx)
        
        # Upper and lower surfaces
        x_upper = x - yt * np.sin(theta)
        y_upper = yc + yt * np.cos(theta)
        
        x_lower = x + yt * np.sin(theta)
        y_lower = yc - yt * np.cos(theta)
        
        # Reverse lower surface for proper ordering
        x_lower = x_lower[::-1]
        y_lower = y_lower[::-1]
        
        coords = np.column_stack([
            np.concatenate([x_upper, x_lower]),
            np.concatenate([y_upper, y_lower])
        ])
    
    elif name == 'NACA4415':
        # High-lift airfoil (4% camber at 40% chord, 15% thickness)
        x = np.linspace(0, 1, 100)
        
        m = 0.04  # maximum camber
        p = 0.4   # location of maximum camber
        t = 0.15  # thickness
        
        # Camber line
        yc = np.where(x < p,
                     m * x / p**2 * (2*p - x),
                     m * (1-x) / (1-p)**2 * (1 + x - 2*p))
        
        # Thickness distribution
        yt = 5 * t * (0.2969*np.sqrt(x) - 0.1260*x - 0.3516*x**2 + 
                      0.2843*x**3 - 0.1015*x**4)
        
        # Camber line slope
        dyc_dx = np.where(x < p,
                         2*m / p**2 * (p - x),
                         2*m / (1-p)**2 * (p - x))
        
        theta = np.arctan(dyc_dx)
        
        # Upper and lower surfaces
        x_upper = x - yt * np.sin(theta)
        y_upper = yc + yt * np.cos(theta)
        
        x_lower = x + yt * np.sin(theta)
        y_lower = yc - yt * np.cos(theta)
        
        # Reverse lower surface
        x_lower = x_lower[::-1]
        y_lower = y_lower[::-1]
        
        coords = np.column_stack([
            np.concatenate([x_upper, x_lower]),
            np.concatenate([y_upper, y_lower])
        ])
    
    return coords


def demonstrate_morphing_physics():
    """
    Main demonstration of morphing interpolation.
    """
    print("\n" + "="*70)
    print("MORPHING WING INTERPOLATION DEMONSTRATION")
    print("="*70)
    
    # Create three airfoils representing your flight phases
    print("\n1. Creating sample airfoils...")
    print("   • Cruise airfoil: NACA 0012 (symmetric, moderate thickness)")
    print("   • Takeoff airfoil: NACA 4415 (high camber, high thickness)")
    print("   • Landing airfoil: NACA 2412 (moderate camber, moderate thickness)")
    
    cruise_airfoil = create_sample_airfoil('NACA0012')
    takeoff_airfoil = create_sample_airfoil('NACA4415')
    landing_airfoil = create_sample_airfoil('NACA2412')
    
    # Example 1: Cruise → Takeoff transition
    print("\n2. Creating Cruise → Takeoff morphing sequence...")
    print("   Method: Camber-Thickness Decomposition (aerodynamically meaningful)")
    
    interpolator_cruise_takeoff = AirfoilInterpolator(
        cruise_airfoil,
        takeoff_airfoil,
        method='camber_thickness'
    )
    
    # Generate morphing sequence
    sequence, lambda_vals = interpolator_cruise_takeoff.generate_morphing_sequence(n_steps=7)
    
    # Plot the sequence
    print("\n3. Visualizing morphing sequence...")
    fig, axes = plt.subplots(2, 4, figsize=(16, 8))
    axes = axes.flatten()
    
    for i, (coords, lam) in enumerate(zip(sequence, lambda_vals)):
        if i < 7:
            ax = axes[i]
            ax.plot(coords[:, 0], coords[:, 1], 'b-', linewidth=2)
            ax.fill(coords[:, 0], coords[:, 1], alpha=0.3)
            ax.set_aspect('equal')
            ax.grid(True, alpha=0.3)
            ax.set_title(f'λ = {lam:.2f}\n{"Cruise" if lam==0 else "Takeoff" if lam==1 else "Transition"}', 
                        fontsize=10, fontweight='bold')
            ax.set_xlabel('x/c', fontsize=9)
            ax.set_ylabel('y/c', fontsize=9)
            ax.set_xlim([-0.05, 1.05])
            ax.set_ylim([-0.15, 0.15])
    
    # Hide the last subplot
    axes[7].axis('off')
    
    plt.suptitle('Cruise → Takeoff Morphing Sequence\n(Camber-Thickness Decomposition)', 
                 fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('morphing_sequence_cruise_takeoff.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Validate smoothness
    print("\n4. Validating interpolation smoothness...")
    print("   (Checking that geometric properties evolve monotonically)")
    validate_interpolation_smoothness(interpolator_cruise_takeoff, n_check=15)
    
    # Example 2: Compare interpolation methods
    print("\n5. Comparing interpolation methods...")
    
    interpolator_linear = AirfoilInterpolator(
        cruise_airfoil,
        takeoff_airfoil,
        method='linear'
    )
    
    interpolator_camber = AirfoilInterpolator(
        cruise_airfoil,
        takeoff_airfoil,
        method='camber_thickness'
    )
    
    # Compare at λ = 0.5
    coords_linear = interpolator_linear.interpolate(0.5)
    coords_camber = interpolator_camber.interpolate(0.5)
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # Linear method
    ax1.plot(coords_linear[:, 0], coords_linear[:, 1], 'r-', linewidth=2, label='Linear')
    ax1.fill(coords_linear[:, 0], coords_linear[:, 1], alpha=0.3, color='red')
    ax1.set_aspect('equal')
    ax1.grid(True, alpha=0.3)
    ax1.set_title('Linear Interpolation (λ=0.5)', fontweight='bold')
    ax1.set_xlabel('x/c')
    ax1.set_ylabel('y/c')
    ax1.legend()
    
    # Camber-thickness method
    ax2.plot(coords_camber[:, 0], coords_camber[:, 1], 'b-', linewidth=2, label='Camber-Thickness')
    ax2.fill(coords_camber[:, 0], coords_camber[:, 1], alpha=0.3, color='blue')
    ax2.set_aspect('equal')
    ax2.grid(True, alpha=0.3)
    ax2.set_title('Camber-Thickness Interpolation (λ=0.5)', fontweight='bold')
    ax2.set_xlabel('x/c')
    ax2.set_ylabel('y/c')
    ax2.legend()
    
    plt.tight_layout()
    plt.savefig('method_comparison.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Compute geometric properties
    print("\n6. Computing geometric properties at λ=0.5...")
    props_linear = interpolator_linear.compute_geometric_properties(coords_linear)
    props_camber = interpolator_camber.compute_geometric_properties(coords_camber)
    
    print("\n   Linear Method:")
    for key, val in props_linear.items():
        print(f"     • {key}: {val:.6f}")
    
    print("\n   Camber-Thickness Method:")
    for key, val in props_camber.items():
        print(f"     • {key}: {val:.6f}")
    
    # Export coordinates for XFOIL
    print("\n7. Exporting coordinates for XFOIL integration...")
    export_for_xfoil(interpolator_camber, n_configs=11, output_dir='./')
    
    print("\n" + "="*70)
    print("DEMONSTRATION COMPLETE")
    print("="*70)
    print("\nNext steps:")
    print("  1. Replace sample airfoils with your actual NASA SC(2)-0714, etc.")
    print("  2. Use exported coordinates in XFOIL to compute CL, CD, CM")
    print("  3. Build lookup tables for Simulink flight dynamics model")
    print("  4. Train RL agent with this aerodynamic database")


def export_for_xfoil(interpolator: AirfoilInterpolator, n_configs: int = 11, 
                     output_dir: str = './'):
    """
    Export interpolated airfoil coordinates in XFOIL format.
    
    Creates n_configs files that can be directly loaded into XFOIL.
    """
    import os
    
    sequence, lambda_vals = interpolator.generate_morphing_sequence(n_configs)
    
    for i, (coords, lam) in enumerate(zip(sequence, lambda_vals)):
        filename = os.path.join(output_dir, f'morphing_airfoil_lambda_{lam:.3f}.dat')
        
        with open(filename, 'w') as f:
            f.write(f'Morphed Airfoil (lambda={lam:.3f})\n')
            for x, y in coords:
                f.write(f'{x:12.8f}  {y:12.8f}\n')
    
    print(f"\n   ✓ Exported {n_configs} airfoil coordinate files")
    print(f"   ✓ Location: {output_dir}")
    print(f"   ✓ Format: XFOIL-compatible .dat files")
    print(f"\n   Usage in XFOIL:")
    print(f"     XFOIL> LOAD morphing_airfoil_lambda_0.500.dat")
    print(f"     XFOIL> OPER")
    print(f"     XFOIL> ALFA 5")


def create_matlab_integration_script():
    """
    Generate MATLAB script template for automated XFOIL runs.
    """
    matlab_script = """
% MATLAB Script: Automated XFOIL Analysis for Morphing Airfoils
% This script runs XFOIL for all interpolated configurations

clear; clc; close all;

% Configuration
lambda_values = 0:0.1:1;  % Morphing parameter values
alpha_range = -5:1:15;    % Angle of attack range (degrees)
Re = 5e6;                 % Reynolds number

% Initialize results storage
CL_database = zeros(length(lambda_values), length(alpha_range));
CD_database = zeros(length(lambda_values), length(alpha_range));
CM_database = zeros(length(lambda_values), length(alpha_range));

% Loop through morphing configurations
for i = 1:length(lambda_values)
    lambda = lambda_values(i);
    filename = sprintf('morphing_airfoil_lambda_%.3f.dat', lambda);
    
    fprintf('Analyzing lambda = %.3f...\\n', lambda);
    
    % Call XFOIL for this configuration
    [CL, CD, CM] = run_xfoil(filename, alpha_range, Re);
    
    CL_database(i, :) = CL;
    CD_database(i, :) = CD;
    CM_database(i, :) = CM;
end

% Save aerodynamic database
save('morphing_aero_database.mat', 'lambda_values', 'alpha_range', ...
     'CL_database', 'CD_database', 'CM_database', 'Re');

fprintf('\\nAerodynamic database created successfully!\\n');

% Visualization
figure;
subplot(1,3,1);
surf(alpha_range, lambda_values, CL_database);
xlabel('Angle of Attack (deg)'); ylabel('Lambda'); zlabel('C_L');
title('Lift Coefficient');
colorbar;

subplot(1,3,2);
surf(alpha_range, lambda_values, CD_database);
xlabel('Angle of Attack (deg)'); ylabel('Lambda'); zlabel('C_D');
title('Drag Coefficient');
colorbar;

subplot(1,3,3);
surf(alpha_range, lambda_values, CM_database);
xlabel('Angle of Attack (deg)'); ylabel('Lambda'); zlabel('C_M');
title('Pitching Moment Coefficient');
colorbar;

function [CL, CD, CM] = run_xfoil(airfoil_file, alpha_range, Re)
    % Interface with XFOIL (requires xfoil executable in path)
    % You'll need to implement this based on your system
    
    % Example placeholder - replace with actual XFOIL call
    % This would use system() command or XFOIL MEX interface
    
    % Placeholder: return dummy data for demonstration
    CL = 0.1 * alpha_range;
    CD = 0.01 + 0.0001 * alpha_range.^2;
    CM = -0.05 - 0.001 * alpha_range;
end
"""
    
    with open('xfoil_automation.m', 'w') as f:
        f.write(matlab_script)
    
    print("\n   ✓ MATLAB integration script created: xfoil_automation.m")


if __name__ == "__main__":
    # Run the demonstration
    demonstrate_morphing_physics()
    
    # Create MATLAB integration template
    print("\n8. Creating MATLAB integration script...")
    create_matlab_integration_script()
    
    print("\n" + "="*70)
    print("All files generated successfully!")
    print("="*70)