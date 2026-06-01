import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import random
from matplotlib.widgets import Button

# Define colors for each face
FACE_COLORS = {
    'U': 'white',
    'D': 'yellow',
    'F': 'green',
    'B': 'blue',
    'L': 'orange
    
    'R': 'red'
}

FACES = ['U', 'D', 'F', 'B', 'L', 'R']

class Cubelet:
    def __init__(self, position):
        self.position = position
        self.colors = {face: FACE_COLORS[face] for face in FACES if self.has_face(face)}

    def has_face(self, face):
        x, y, z = self.position
        return (
            (face == 'U' and y == 2) or
            (face == 'D' and y == 0) or
            (face == 'F' and z == 2) or
            (face == 'B' and z == 0) or
            (face == 'L' and x == 0) or
            (face == 'R' and x == 2)
        )

class RubiksCube:
    def __init__(self):
        self.cubelets = [[[Cubelet((x, y, z)) for z in range(3)] for y in range(3)] for x in range(3)]

    def rotate_face(self, face, clockwise=True):
        layer = []
        if face == 'U':
            for x in range(3):
                for z in range(3):
                    layer.append(self.cubelets[x][2][z])
            layer = rotate_layer(layer, clockwise)
            for i, (x, z) in enumerate([(x, z) for x in range(3) for z in range(3)]):
                self.cubelets[x][2][z] = layer[i]
        elif face == 'D':
            for x in range(3):
                for z in range(3):
                    layer.append(self.cubelets[x][0][z])
            layer = rotate_layer(layer, clockwise)
            for i, (x, z) in enumerate([(x, z) for x in range(3) for z in range(3)]):
                self.cubelets[x][0][z] = layer[i]
        elif face == 'F':
            for x in range(3):
                for y in range(3):
                    layer.append(self.cubelets[x][y][2])
            layer = rotate_layer(layer, clockwise)
            for i, (x, y) in enumerate([(x, y) for x in range(3) for y in range(3)]):
                self.cubelets[x][y][2] = layer[i]
        elif face == 'B':
            for x in range(3):
                for y in range(3):
                    layer.append(self.cubelets[x][y][0])
            layer = rotate_layer(layer, clockwise)
            for i, (x, y) in enumerate([(x, y) for x in range(3) for y in range(3)]):
                self.cubelets[x][y][0] = layer[i]
        elif face == 'L':
            for y in range(3):
                for z in range(3):
                    layer.append(self.cubelets[0][y][z])
            layer = rotate_layer(layer, clockwise)
            for i, (y, z) in enumerate([(y, z) for y in range(3) for z in range(3)]):
                self.cubelets[0][y][z] = layer[i]
        elif face == 'R':
            for y in range(3):
                for z in range(3):
                    layer.append(self.cubelets[2][y][z])
            layer = rotate_layer(layer, clockwise)
            for i, (y, z) in enumerate([(y, z) for y in range(3) for z in range(3)]):
                self.cubelets[2][y][z] = layer[i]

    def scramble(self, n=20):
        moves = ['U', 'D', 'F', 'B', 'L', 'R']
        for _ in range(n):
            move = random.choice(moves)
            clockwise = random.choice([True, False])
            self.rotate_face(move, clockwise)

def rotate_layer(layer, clockwise):
    grid = np.array(layer).reshape((3, 3))
    rotated = np.rot90(grid, -1 if clockwise else 1)
    return rotated.flatten().tolist()

def draw_cube(ax, cube):
    ax.clear()
    ax.set_xlim([0, 3])
    ax.set_ylim([0, 3])
    ax.set_zlim([0, 3])
    ax.set_box_aspect([1, 1, 1])
    ax.axis('off')
    ax.set_facecolor('#f0f0f0')

    for x in range(3):
        for y in range(3):
            for z in range(3):
                cubelet = cube.cubelets[x][y][z]
                draw_cubelet(ax, x, y, z, cubelet.colors)

def draw_cubelet(ax, x, y, z, colors):
    size = 0.95
    ox, oy, oz = x, y, z
    faces = {
        'U': ([ox, ox+size, ox+size, ox], [oy+size, oy+size, oy+size, oy+size], [oz, oz, oz+size, oz+size]),
        'D': ([ox, ox+size, ox+size, ox], [oy, oy, oy, oy], [oz, oz, oz+size, oz+size]),
        'F': ([ox, ox+size, ox+size, ox], [oy, oy, oy+size, oy+size], [oz+size, oz+size, oz+size, oz+size]),
        'B': ([ox, ox+size, ox+size, ox], [oy, oy, oy+size, oy+size], [oz, oz, oz, oz]),
        'L': ([ox, ox, ox, ox], [oy, oy+size, oy+size, oy], [oz, oz, oz+size, oz+size]),
        'R': ([ox+size, ox+size, ox+size, ox+size], [oy, oy+size, oy+size, oy], [oz, oz, oz+size, oz+size]),
    }

    for face, (xs, ys, zs) in faces.items():
        if face in colors:
            verts = [list(zip(xs, ys, zs))]
            poly = Poly3DCollection(verts, facecolors=colors[face], edgecolor='black', linewidths=1, alpha=1.0)
            ax.add_collection3d(poly)

def show_interactive_cube():
    cube = RubiksCube()
    fig = plt.figure(figsize=(12, 10), facecolor='#f0f0f0')
    fig.suptitle("Interactive 3D Rubik's Cube with 360° Rotation", fontsize=16, y=0.95)

    gs = fig.add_gridspec(2, 2, width_ratios=[3, 1], height_ratios=[4, 1])

    ax = fig.add_subplot(gs[0, 0], projection='3d')
    ax.set_title("Visualization", pad=20)
    draw_cube(ax, cube)

    control_ax = fig.add_subplot(gs[0, 1])
    control_ax.axis('off')
    control_ax.set_title("Controls", pad=20)

    button_ax = fig.add_subplot(gs[1, :])
    button_ax.axis('off')

    control_ax.text(0.1, 0.9,
                    "Keyboard Controls:\n"
                    "u,d,f,b,l,r - Clockwise\n"
                    "U,D,F,B,L,R - Counter-clockwise\n"
                    "s - Scramble\n"
                    "r - Reset\n"
                    "arrows - Rotate view",
                    fontsize=10, va='top')

    btn_width = 0.08
    btn_height = 0.04

    btn_u = Button(plt.axes([0.05, 0.05, btn_width, btn_height]), 'U', color=FACE_COLORS['U'], hovercolor='lightgray')
    btn_d = Button(plt.axes([0.15, 0.05, btn_width, btn_height]), 'D', color=FACE_COLORS['D'], hovercolor='lightgray')
    btn_f = Button(plt.axes([0.25, 0.05, btn_width, btn_height]), 'F', color=FACE_COLORS['F'], hovercolor='lightgray')
    btn_b = Button(plt.axes([0.35, 0.05, btn_width, btn_height]), 'B', color=FACE_COLORS['B'], hovercolor='lightgray')
    btn_l = Button(plt.axes([0.45, 0.05, btn_width, btn_height]), 'L', color=FACE_COLORS['L'], hovercolor='lightgray')
    btn_r = Button(plt.axes([0.55, 0.05, btn_width, btn_height]), 'R', color=FACE_COLORS['R'], hovercolor='lightgray')

    btn_U = Button(plt.axes([0.05, 0.10, btn_width, btn_height]), 'U\'', color='lightgray', hovercolor=FACE_COLORS['U'])
    btn_D = Button(plt.axes([0.15, 0.10, btn_width, btn_height]), 'D\'', color='lightgray', hovercolor=FACE_COLORS['D'])
    btn_F = Button(plt.axes([0.25, 0.10, btn_width, btn_height]), 'F\'', color='lightgray', hovercolor=FACE_COLORS['F'])
    btn_B = Button(plt.axes([0.35, 0.10, btn_width, btn_height]), 'B\'', color='lightgray', hovercolor=FACE_COLORS['B'])
    btn_L = Button(plt.axes([0.45, 0.10, btn_width, btn_height]), 'L\'', color='lightgray', hovercolor=FACE_COLORS['L'])
    btn_R = Button(plt.axes([0.55, 0.10, btn_width, btn_height]), 'R\'', color='lightgray', hovercolor=FACE_COLORS['R'])

    btn_scramble = Button(plt.axes([0.65, 0.10, 0.10, btn_height]), 'Scramble', color='#ff9999', hovercolor='#ff6666')
    btn_reset = Button(plt.axes([0.65, 0.05, 0.10, btn_height]), 'Reset', color='#99ff99', hovercolor='#66ff66')
    btn_rotate = Button(plt.axes([0.76, 0.05, 0.20, btn_height]), '360° Rotation', color='#9999ff', hovercolor='#6666ff')

    # Button callbacks
    btn_u.on_clicked(lambda x: (cube.rotate_face('U', True), draw_cube(ax, cube), plt.draw()))
    btn_d.on_clicked(lambda x: (cube.rotate_face('D', True), draw_cube(ax, cube), plt.draw()))
    btn_f.on_clicked(lambda x: (cube.rotate_face('F', True), draw_cube(ax, cube), plt.draw()))
    btn_b.on_clicked(lambda x: (cube.rotate_face('B', True), draw_cube(ax, cube), plt.draw()))
    btn_l.on_clicked(lambda x: (cube.rotate_face('L', True), draw_cube(ax, cube), plt.draw()))
    btn_r.on_clicked(lambda x: (cube.rotate_face('R', True), draw_cube(ax, cube), plt.draw()))

    btn_U.on_clicked(lambda x: (cube.rotate_face('U', False), draw_cube(ax, cube), plt.draw()))
    btn_D.on_clicked(lambda x: (cube.rotate_face('D', False), draw_cube(ax, cube), plt.draw()))
    btn_F.on_clicked(lambda x: (cube.rotate_face('F', False), draw_cube(ax, cube), plt.draw()))
    btn_B.on_clicked(lambda x: (cube.rotate_face('B', False), draw_cube(ax, cube), plt.draw()))
    btn_L.on_clicked(lambda x: (cube.rotate_face('L', False), draw_cube(ax, cube), plt.draw()))
    btn_R.on_clicked(lambda x: (cube.rotate_face('R', False), draw_cube(ax, cube), plt.draw()))

    btn_scramble.on_clicked(lambda x: (cube.scramble(), draw_cube(ax, cube), plt.draw()))
    btn_reset.on_clicked(lambda x: (cube.__init__(), draw_cube(ax, cube), plt.draw()))

    def animate_rotation():
        for i in range(72):
            ax.view_init(elev=30, azim=i * 5)
            plt.draw()
            plt.pause(0.01)
        ax.view_init(elev=30, azim=45)

    btn_rotate.on_clicked(lambda x: animate_rotation())

    def on_key(event):
        if event.key in ['u', 'd', 'f', 'b', 'l', 'r']:
            cube.rotate_face(event.key.upper(), True)
        elif event.key in ['U', 'D', 'F', 'B', 'L', 'R']:
            cube.rotate_face(event.key, False)
        elif event.key == 's':
            cube.scramble()
        elif event.key == 'r':
            cube.__init__()
        elif event.key == 'left':
            ax.azim -= 10
        elif event.key == 'right':
            ax.azim += 10
        elif event.key == 'up':
            ax.elev += 10
        elif event.key == 'down':
            ax.elev -= 10
        draw_cube(ax, cube)
        plt.draw()

    fig.canvas.mpl_connect('key_press_event', on_key)

    ax.view_init(30, 45)
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    show_interactive_cube()
