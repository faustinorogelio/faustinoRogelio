import numpy as np

def euler_a_cuaternion(pitch, roll, yaw):
    """Convierte ángulos en grados al espacio de ejes OpenGL (X=Pitch, Y=Yaw, Z=Roll)"""
    p = np.radians(pitch) * 0.5   # Rotación en X
    y = np.radians(-yaw) * 0.5    # Rotación en Y
    r = np.radians(-roll) * 0.5   # Rotación en Z

    cy, sy = np.cos(y), np.sin(y)
    cp, sp = np.cos(p), np.sin(p)
    cr, sr = np.cos(r), np.sin(r)

    # Orden intrínseco Y (Yaw) -> X (Pitch) -> Z (Roll)
    w = cy * cp * cr + sy * sp * sr
    x = cy * sp * cr + sy * cp * sr
    y_q = sy * cp * cr - cy * sp * sr
    z = cy * cp * sr - sy * sp * cr
    
    q = np.array([w, x, y_q, z], dtype=np.float32)
    return q / np.linalg.norm(q)

def slerp(q1, q2, t):
    """Interpolación lineal esférica entre dos cuaterniones"""
    dot = np.dot(q1, q2)
    # Tomar siempre el camino más corto en la esfera 4D
    if dot < 0.0:
        q2 = -q2
        dot = -dot

    if dot > 0.9995:
        res = q1 + t * (q2 - q1)
        return res / np.linalg.norm(res)

    theta_0 = np.arccos(np.clip(dot, -1.0, 1.0))
    sin_theta_0 = np.sin(theta_0)
    theta = theta_0 * t
    sin_theta = np.sin(theta)

    s1 = np.cos(theta) - dot * sin_theta / sin_theta_0
    s2 = sin_theta / sin_theta_0
    return (s1 * q1) + (s2 * q2)

def cuaternion_a_matriz_opengl(q):
    """Convierte [w, x, y, z] a matriz 4x4 column-major lista para glMultMatrixf"""
    w, x, y, z = q
    m = np.array([
        [1 - 2*(y*y + z*z),     2*(x*y - w*z),     2*(x*z + w*y), 0.0],
        [    2*(x*y + w*z), 1 - 2*(x*x + z*z),     2*(y*z - w*x), 0.0],
        [    2*(x*z - w*y),     2*(y*z + w*x), 1 - 2*(x*x + y*y), 0.0],
        [              0.0,               0.0,               0.0, 1.0]
    ], dtype=np.float32)
    return np.ascontiguousarray(m.T)