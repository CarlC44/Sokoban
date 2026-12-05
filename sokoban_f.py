# -*- coding: utf-8 -*-

try:  # import as appropriate for 2.x vs. 3.x
    import tkinter as tk
    import tkinter.messagebox as tkMessageBox
except:
    import Tkinter as tk
    import tkMessageBox

from sokobanXSBLevels import *
from enum import Enum
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def image_path(filename):
    return os.path.join(BASE_DIR, filename)

"""
Direction :
    Utile pour gérer le calcul des positions pour les mouvements
"""
class Direction(Enum):
    Up = 1
    Down = 2
    Left = 3
    Right = 4

"""
Position :
    - stockage de coordoannées x et y,
    - vérification de x et y par rapport à une matrice
    - calcule de position relative à partir d'un offset (un décalage) et une direction 
"""


class Position(object):
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __str__(self):
        return 'Position(' + str(self.x) + ',' + str(self.y) + str(')') 

    def getX(self):
        return self.x

    def getY(self):
        return self.y

    # retoune la position vers la direction #direction en tenant compte de l'offset
    #   Position(3,4).positionTowards(Direction.Right, 2) == Position(5,4)
    def positionTowards(self, direction, offset):
        " a compléter "
         # Copie les coordonnées actuelles
        new_x, new_y = self.x, self.y
    
        # Modifie les coordonnées en fonction de la direction
        if direction == Direction.Up:
            new_y -= offset
        elif direction == Direction.Down:
            new_y += offset
        elif direction == Direction.Left:
            new_x -= offset
        elif direction == Direction.Right:
            new_x += offset
    
        # Retourne une nouvelle instance de Position avec les nouvelles coordonnées
        return Position(new_x, new_y)

    # Retourne True si les coordonnées sont valides dans le wharehouse
    def isValidInWharehouse(self, wharehouse):
        return wharehouse.isPositionValid(self)

    # Convertit le receveur en une position correspondante dans un Canvas
    def asCanvasPositionIn(self, elem):
        lx = self.getX() * elem.getWidth() 
        ly = self.getY() * elem.getHeight()
        return Position(lx, ly)

"""
WharehousePlan : Plan de l'entrepot pour stocker les éléments.
    Les éléments sont stockés dans une matrice (#rawMatrix)
"""
class WharehousePlan(object):
    def __init__(self):
        # la matrice d'Elem
        self.rawMatrix = []
        
    

    def appendRow(self, row):
       self.rawMatrix.append(row)
        
    def at(self, position):
        if not self.isPositionValid(position):
            return None
        return self.rawMatrix[position.y][position.x]
    
    def atPut(self, position, elem):
        if position.isValidInWharehouse(self):
            self.rawMatrix[position.y][position.x] = elem
        return elem
        
    def isPositionValid(self, position):
        if not self.rawMatrix:
            return False
        if position.y < 0 or position.y >= len(self.rawMatrix):
            return False
        if position.x < 0 or position.x >= len(self.rawMatrix[position.y]):
            return False
        return True
 
    def hasFreePlaceAt(self, position):
        return self.at(position).isFreePlace()

    def asXsbMatrix(self):
        return xsbMatrix(self.rawMatrix)
    
"""
Floor :
    Représente une case vide de la matrice
    (pas de None dans la matrice)
"""
class Floor(object):
    def __init__(self):
        None
    def isMovable(self):
        return False
    def canBeCovered(self):
        return True
    def xsbChar(self):
        return ' '
    def isFreePlace(self):
        return True
"""
Goal :
    Représente une localisation à recouvrir d'un BOX (objectif du jeu).
    Le déménageur doit parvenir à couvrir toutes ces cellules à partir des caisses.
    Un Goal est static, il est toujours déssiné en dessous :
        Le zOrder est assuré par le tag du create_image (tag='static')
        et self.canvas.tag_raise("movable","static") dans Level
"""
class Goal(object):
    def __init__(self, canvas, position):
        self.canvas = canvas
        self.position = position  
        self.image = tk.PhotoImage(file=image_path('goal.png'))  
        self.canvas.create_image(position.x * 64, position.y * 64, anchor=tk.NW, image=self.image,tags="static")
    
    def isMovable(self):
        return False

    def getHeight(self):
        return self.height
    
    def getWidth(self):
        return self.width

    def canBeCovered(self):
        return True
        
    def xsbChar(self):
        return '.'

    def isFreePlace(self):
        return False

"""
Wall : pour délimiter les murs
    Le déménageur ne peut pas traverser un mur.
    Un Wall est static, il est toujours déssiné en dessous :
        Le zOrder est assuré par le tag du create_image (tag='static')
        et self.canvas.tag_raise("movable","static") dans Level
"""
class Wall(object):
    def __init__(self, canvas, position):
        self.canvas = canvas
        self.position = position  # Set the position received as parameter
        self.image = tk.PhotoImage(file=image_path('wall.png'))  # Load the wall image
        self.canvas.create_image(position.x * 64, position.y * 64, anchor=tk.NW, image=self.image,tags="static")
    
    def getHeight(self):
        return self.height
    
    def getWidth(self):
        return self.width

    def isMovable(self):
        return False

    def canBeCovered(self):
        return False

    def xsbChar(self):
        return '#'

    def isFreePlace(self):
        return False

"""
Box : Caisse à déplacer par le déménageur.
    Etant donné qu'une caisse doit être déplacé, le canvas et la matrice sont necessaires pour
    reconstruire l'image et mettre en oeuvre sont déplacement (dans le canvas et dans la matrice)
    Un Box est "movable", il est toujours déssiné au dessus des objets "static" :
        Le zOrder est assuré par le tag du create_image (tag='movable')
        et self.canvas.tag_raise("movable","static") dans Level
    Un Box est représenté differemment (image différente) suivant qu'il se situe sur un emplacement marqué par un Goal ou non.
 """
class Box(object):
    def __init__(self, canvas, wharehouse, position, onGoal):
        self.canvas = canvas
        self.position = position  
        self.wharehouse= wharehouse
        self.onGoal = onGoal
        
        if self.onGoal:
            self.image = tk.PhotoImage(file=image_path('boxOnTarget.png'))
        else:
            self.image = tk.PhotoImage(file=image_path('box.png'))

        self.boxId = self.canvas.create_image(position.x * 64, position.y * 64, anchor=tk.NW, image=self.image,tags="movable")
    
    def getHeight(self):
        return self.height
    
    def getWidth(self):
        return self.width

    def isMovable(self):
        return True

    def canBeCovered(self):
        return False

    def moveTowards(self, direction):
        return None
    def xsbChar(self):
        if self.under.isFreePlace():
            return '$'
        else:
            return '*'

    def isFreePlace(self):
        return False

    def startGoalCoveredAnimation(self):
        return None
 
    def cleanUpAnimation(self):
        return None
  
    def goalCoveredAnimation(self):
        return None

 
"""
Mover : C'est  le déménageur.
    La classe Mover met en oeuvre la logique du jeu dans #canMove et #moveTowards.
    Etant donné qu'un Mover se déplace, le canvas et la matrice sont necessaires pour
    reconstruire l'image et mettre en oeuvre sont déplacement (dans le canvas et dans la matrice)
    Un Mover est "movable", il est toujours déssiné au dessus des objets "static" :
        Le zOrder est assuré par le tag du create_image (tag='movable')
        et self.canvas.tag_raise("movable","static") dans Level
    Un Box est représenté differemment (image différente) suivant la direction de déplacement (même si le dépplacement s'avère impossible).
"""
class Mover(object):
    def __init__(self, canvas, wharehouse, position):
        self.canvas = canvas
        self.wharehouse = wharehouse
        self.position = position
        self.playerX = position.x
        self.playerY = position.y
        self.image = tk.PhotoImage(file=image_path('player.png'))
        self.playerId=self.canvas.create_image(position.x * 64,position.y * 64,anchor=tk.NW,image=self.image,tags="movable")

    def getHeight(self):
        return self.height

    def getWidth(self):
        return self.width

    def isMoveable(self):
        return True

    def moveInCanvas(self, direction):
        return None

    def canMove(self, direction):
        """Retourne True si le Mover peut se déplacer dans la direction demandée."""
        return None

    def moveTowards(self, direction):
        """Pour le déplacement, penser à déplacer éventuellemnt le Box."""
        if event.keysym == 'Left':
            self.canvas.move(self.mover.playerId,-10,0)
            #print('gauche')
        elif event.keysym == 'Right':
            self.canvas.move(self.mover.playerId,+10,0)
           # print('droite')
        elif event.keysym == 'Up':
            self.canvas.move(self.mover.playerId,0,-10)
           # print('up')
            
        elif  event.keysym == 'Down':
               self.canvas.move(self.mover.playerId,0,+10)
    def setupImageForDirection(self, direction):
        """Change l'image en fonction de la direction."""
        if direction == Direction.Up:
           self.image = tk.PhotoImage(file=image_path('playerUp.png'))
        elif direction == Direction.Down:
           self.image = tk.PhotoImage(file=image_path('playerDown.png'))
        elif direction == Direction.Right:
           self.image = tk.PhotoImage(file=image_path('playerRight.png'))
        elif direction == Direction.Left:
           self.image = tk.PhotoImage(file=image_path('playerLeft.png'))


        
        self.canvas.delete(self.playerId) 
        self.playerId=self.canvas.create_image(self.position.x * 64,self.position.y * 64,anchor=tk.NW,image=self.image, tags="movable")

    def push(self, direction):
        """Pour le déplacement, gère les animations et le mouvement."""
        self.setupImageForDirection(direction)
        if not self.canMove(direction):
            self.startImpossiblePushAnimation()
            return
        self.moveTowards(direction)

    def xsbChar(self):
        return '@' if self.under.isFreePlace() else '+'

    def isFreePlace(self):
        return False

    def startImpossiblePushAnimation(self):
        return None

    def cleanUpAnimation(self):
        return None

    def impossiblePushAnimation(self):
        return None

"""
    Le jeux avec tout ce qu'il faut pour dessiner et stocker/gérer la matrice d'éléments
    
"""
class Level(object):
    def __init__(self, root, xsbMatrix):
        self.root = root
        self.wharehouse = WharehousePlan()
        self.wallIds = []
        self.player=[]
        self.box=[]
        self.goal=[]
        # calcul des dimensions de la matrice
        nbrows = len(xsbMatrix)
        nbcolumns = 0

        for line in xsbMatrix:
            nbc = len(line)
            if nbc > nbcolumns:
                nbcolumns = nbc

        self.height = nbrows * 64 
        self.width = nbcolumns * 64 
 
        self.canvas = tk.Canvas(self.root, width=self.width, height=self.height, bg="gray")
        self.canvas.pack()

        self.initWharehouseFromXsb(xsbMatrix)
        self.root.bind("<Key>", self.keypressed)

    def initWharehouseFromXsb(self,xsbMatrix):
        # legend :
        #   '#' = wall,  '$' = box, '.' = goal, '*' = box on goal, '@' = mover, '+' = mover on goal, '-' = floor, ' ' = floor
        self.matrix = []
        self.static=[]
        self.movable=[]
        nbcolumns=0
        for line in xsbMatrix:
            nbc = len(line)
            if nbc > nbcolumns:
                nbcolumns = nbc
        for lineIdx in range(len(xsbMatrix)):
            self.matrix.append([])
            self.movable.append([])
            self.static.append([])
            for elemIdx in range(nbcolumns):
                self.matrix[lineIdx].append(None)
                self.static[lineIdx].append(None)
                self.movable[lineIdx].append(None)

        for lineIdx in range(len(xsbMatrix)):
            for elemIdx in range(nbcolumns):
                self.wharehouse.appendRow([None] * nbcolumns)

        y = 0
        for lineIdx in range(len(xsbMatrix)):
            x = 0
            for elemIdx in range(len(xsbMatrix[lineIdx])):
                e = xsbMatrix[lineIdx][elemIdx]
                position = Position(x, y)
                if e == '#':
                    wall = Wall(self.canvas,position)
                    self.static[y][x]=wall
                    self.wallIds.append(wall)
                    self.wharehouse.atPut(position, wall)
                    
                elif e == '@':
                    self.mover=Mover(self.canvas,self.wharehouse,position)
                    self.movable[y][x]=self.mover
                    self.player.append(self.mover)
                    self.wharehouse.atPut(position, self.mover)
                elif e== '$':
                    box=Box(self.canvas,self.wharehouse,position,False)
                    self.movable[y][x]=box
                    self.box.append(box)
                    self.wharehouse.atPut(position,box )
                elif e== '*':
                    box=Box(self.canvas,self.wharehouse,position,True)
                    goal=Goal(self.canvas,position)
                    self.static[y][x]=goal
                    self.movable[y][x]=box
                    self.box.append(box)
                    self.goal.append(goal)
                    self.wharehouse.atPut(position,box )

                elif e== '.':
                    goal=Goal(self.canvas,position)
                    self.static[y][x]=goal
                    self.goal.append(goal)
                    self.wharehouse.atPut(position,goal)
                elif e == '+':
                    goal=Goal(self.canvas,position)
                    self.static[y][x]=goal
                    self.mover=Mover(self.canvas,self.wharehouse,position)
                    self.movable[y][x]=self.mover
                    self.player.append(self.mover)
                    self.goal.append(goal)
                    self.wharehouse.atPut(position,self.mover)
                else:
                    None
                x = x + 1
            y = y + 1
            x = 0
        self.canvas.tag_raise("movable","static")
         
    def keypressed(self, event):
        directions = {
            'Up': (0, -1, Direction.Up, 'playerUp.png'),
            'Down': (0, 1, Direction.Down, 'playerDown.png'),
            'Left': (-1, 0, Direction.Left, 'playerLeft.png'),
            'Right': (1, 0, Direction.Right, 'playerRight.png'),
        }
        if event.keysym not in directions:
            return

        dx, dy, direction, filename = directions[event.keysym]
        old_x = self.mover.playerX
        old_y = self.mover.playerY
        new_x = old_x + dx
        new_y = old_y + dy

        if new_y < 0 or new_y >= len(self.movable):
            return
        if new_x < 0 or new_x >= len(self.movable[new_y]):
            return

        target = self.movable[new_y][new_x]
        static_target = self.static[new_y][new_x]

        if isinstance(static_target, Wall):
            self.mover.image = tk.PhotoImage(file=image_path(filename))
            self.canvas.itemconfigure(self.mover.playerId, image=self.mover.image)
            return

        if isinstance(target, Box):
            box_new_x = new_x + dx
            box_new_y = new_y + dy
            if box_new_y < 0 or box_new_y >= len(self.movable):
                return
            if box_new_x < 0 or box_new_x >= len(self.movable[box_new_y]):
                return
            if isinstance(self.static[box_new_y][box_new_x], Wall):
                return
            if isinstance(self.movable[box_new_y][box_new_x], (Mover, Box)):
                return

            box = target
            box.onGoal = isinstance(self.static[box_new_y][box_new_x], Goal)
            box.image = tk.PhotoImage(
                file=image_path('boxOnTarget.png' if box.onGoal else 'box.png')
            )
            self.canvas.itemconfigure(box.boxId, image=box.image)
            self.canvas.move(box.boxId, dx * 64, dy * 64)
            box.position = Position(box_new_x, box_new_y)
            self.movable[box_new_y][box_new_x] = box
            self.movable[new_y][new_x] = None

        elif target is not None:
            return

        self.mover.image = tk.PhotoImage(file=image_path(filename))
        self.canvas.itemconfigure(self.mover.playerId, image=self.mover.image)
        self.canvas.move(self.mover.playerId, dx * 64, dy * 64)
        self.movable[old_y][old_x] = None
        self.movable[new_y][new_x] = self.mover
        self.mover.playerX = new_x
        self.mover.playerY = new_y
        self.mover.position = Position(new_x, new_y)
        
     

class Sokoban(object):
    
        def __init__(self):
            self.root = tk.Tk()
            self.root.resizable(False, False)
            self.root.title("Sokoban")
            print('Sokoban: ' + str(len(SokobanXSBLevels)) + ' levels')
            if len(sys.argv) > 1:
                try:
                    niveau = int(sys.argv[1])
                except ValueError:
                    niveau = 1
            else:
                niveau = 1
            if not 0 <= niveau < len(SokobanXSBLevels):
                print('Niveau invalide: utilisation du niveau 1')
                niveau = 1
            
            self.level = Level(self.root, SokobanXSBLevels[niveau])
            self.root.bind("<Key>", self.level.keypressed)
              #  ['-','-','$','+','$','.','-','.','.','.','.','-','-','
            #self.level = Level(self.root, [.','.','-','-','.','-'] ])
            #self.level = Level(self.root, [ ['@'] ])
     
        def play(self):
            self.root.mainloop()

    
   # Main Level class
   


Sokoban().play()

