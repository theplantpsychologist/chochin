"""
Units are default in cm
"""

import numpy as np
from numpy import sin, cos, pi
import pyvista as pv

# ====================
# Define parameters
# Lengths are default in cm
# ====================

HEIGHT = 15
coeffs = [2.5,1,1,-0.8]
R0 = 5
Rf = 2
r_func = lambda z: R0 + (Rf-R0)*z/HEIGHT + sum(coeffs[i] * sin((i+1) * pi * z /HEIGHT) for i in range(len(coeffs)))

RESOLUTION_Z = 30 # number of rings
RESOLUTION_THETA = 60


THICKNESS = 0.3 #3mm laser cut for frames
WIDTH = 2 # notch depth
L = 2 


# ====================
# Surface mesh
z = np.linspace(0, HEIGHT, RESOLUTION_Z)
r = r_func(z)  # Example function for radius as a function of z
if max(r)-WIDTH > 2*max(R0,Rf):
    print(Warning("WARNING: the frame might not be able to be removed from the surface under the current parameters."))
    
# 3. Create the 2D profile in the XZ plane
# To revolve around the Z-axis, we define points as (r, 0, z)
points = np.zeros((RESOLUTION_Z, 3))
points[:, 0] = r  # X-coordinate is the radius
points[:, 2] = z  # Z-coordinate is the height

# Create a PolyData object from the points
profile = pv.PolyData(points)
# Create lines connecting the points to form the profile curve
lines = np.full((RESOLUTION_Z - 1, 3), 2, dtype=np.int_)
lines[:, 1] = np.arange(0, RESOLUTION_Z - 1)
lines[:, 2] = np.arange(1, RESOLUTION_Z)
profile.lines = lines

# 4. Perform the revolution
mesh = profile.extrude_rotate(resolution=RESOLUTION_THETA, rotation_axis=(0, 0, 1), capping=True)

# 5. Plotting
mesh.compute_normals(inplace=True, cell_normals=False, point_normals=True)

# =========================
# Elastic struts mesh
struts_points = []
struts_lines = []
point_index = 0

for z_val, r_val in zip(z, r):
    # Create circle of points at height z_val with radius r_val
    theta = np.linspace(0, 2 * pi, RESOLUTION_THETA, endpoint=False)
    x = r_val * np.cos(theta)
    y = r_val * np.sin(theta)
    z_array = np.full_like(theta, z_val)
    
    # Add points for this circle
    circle_points = np.column_stack([x, y, z_array])
    struts_points.append(circle_points)
    
    # Create lines connecting points in the circle
    for i in range(RESOLUTION_THETA):
        p1 = point_index + i
        p2 = point_index + (i + 1) % RESOLUTION_THETA
        struts_lines.append([2, p1, p2])
    point_index += RESOLUTION_THETA

struts_points = np.vstack(struts_points)
struts_lines_flat = np.hstack(struts_lines)
struts_mesh = pv.PolyData(struts_points)
struts_mesh.lines = struts_lines_flat

# =========================
# Plotting
plotter = pv.Plotter()

plotter.add_mesh(
    mesh, 
    color="cyan", 
    show_edges=False,      # Hide wireframe
    edge_color="cyan",
    smooth_shading=True,   # Use the computed normals
    opacity=0.3, 
    # backface_culling=False, # <--- CRITICAL: Prevents seeing "back" rings through the front
    # ambient=0.3,           # Add a bit of base light
    specular=0.5           # Add some "shine" to define the shape
)

plotter.add_mesh(
    struts_mesh, 
    color="red", 
    edge_color="red", 
    smooth_shading=False, 
    opacity=0.5,
    show_vertices=False,
    point_size=0.01,
    style="surface",
    render_lines_as_tubes=True,
    line_width=2
)



plotter.add_axes()
# plotter.show_grid()

print("\nDisplaying plot...")
plotter.enable_terrain_style()
plotter.show()

print("==== End ====")