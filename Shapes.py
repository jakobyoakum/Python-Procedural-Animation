# -*- coding: utf-8 -*-
"""
Created on Mon Oct 20 09:16:25 2025

@author: jakob
"""


lisard = {
    'segment distance':15,
    'stride length': 50,
    'segment widths': [20, 22, 20, 15, 15, 20, 23, 24, 25, 24, 20, 15, 10,  7,  6,  5,  5,  3],
  # index number 0,  1,  2,  3,  4,  5,  6,  7,  8,  9, 10, 11, 12, 13, 14, 15, 16, 17
               # head-------neck-----shoulders--mid----hips------tail-----------------
    'eyes': {
        "right eye": {
            'segment index': 1,
            'size': 10,
            'color': (100,100, 255),
            'offset': (10,0)
            },
        "left eye": {
            'segment index': 1,
            'size': 10,
            'color':(100,100, 255),
            'offset': (-10,0)}
        },
    'legs': {
        "front right": {
            'segment index': 6,
            'shape': {
                'lengths': [25,20,6],
                'widths': [13,9,7]
                },
            'target': (40, 40),
            'offset': (20,0)
            },
        "front left": {
            'segment index': 6,
            'shape': {
                'lengths': [25,20,6],
                'widths': [13,9,7]
                },
            'target': (-40, 40),
            'offset': (-20,0)
            },
        "back right": {
            'segment index': 10,
            'shape': {
                'lengths': [25,20,6],
                'widths': [13,9,7]
                },
            'target': (40, 0),
            'offset': (20,0)
            },
        "back left": {
            'segment index': 10,
            'shape': {
                'lengths': [25, 20, 6],
                'widths': [13,9,7]
                },
            'target': (-40, 0),
            'offset': (-20,0)
            }
        }
    }

frog = {
    'segment distance': 14,
    'stride length': 40,
    'segment widths': [18, 22, 25, 22, 18, 14, 10],
    'eyes': {
        "right eye": {
            'segment index': 1,
            'size': 9,
            'color': (50, 200, 50),
            'offset': (8, -6)
        },
        "left eye": {
            'segment index': 1,
            'size': 9,
            'color': (50, 200, 50),
            'offset': (-8, -6)
        }
    },
    'legs': {
        "front right": {
            'segment index': 3,
            'shape': {'lengths': [15, 12, 8], 'widths': [10, 8, 5]},
            'target': (25, 25),
            'offset': (10, 0)
        },
        "front left": {
            'segment index': 3,
            'shape': {'lengths': [15, 12, 8], 'widths': [10, 8, 5]},
            'target': (-25, 25),
            'offset': (-10, 0)
        },
        "back right": {
            'segment index': 5,
            'shape': {'lengths': [30, 20, 10], 'widths': [14, 10, 6]},
            'target': (30, -10),
            'offset': (12, 0)
        },
        "back left": {
            'segment index': 5,
            'shape': {'lengths': [30, 20, 10], 'widths': [14, 10, 6]},
            'target': (-30, -10),
            'offset': (-12, 0)
        }
    }
}

fish = {
    'segment distance': 10,
    'stride length': 20,
    'segment widths': [10, 15, 20, 18, 15, 12, 9, 6, 4, 2],
    'eyes': {
        "right eye": {
            'segment index': 1,
            'size': 6,
            'color': (0, 0, 0),
            'offset': (6, 2)
        },
        "left eye": {
            'segment index': 1,
            'size': 6,
            'color': (0, 0, 0),
            'offset': (-6, 2)
        }
    },
    'legs': {
        "top fin": {
            'segment index': 4,
            'shape': {'lengths': [12, 8], 'widths': [4, 2]},
            'target': (0, -20),
            'offset': (0, 0)
        },
        "bottom fin": {
            'segment index': 5,
            'shape': {'lengths': [12, 8], 'widths': [4, 2]},
            'target': (0, 20),
            'offset': (0, 0)
        },
        "blank1": {
            'segment index': 5,
            'shape': {'lengths': [0, 0], 'widths': [0, 0]},
            'target': (0, 20),
            'offset': (0, 0)
        },
        "blank2": {
            'segment index': 5,
            'shape': {'lengths': [0, 0], 'widths': [0, 0]},
            'target': (0, 20),
            'offset': (0, 0)
        }
    }
}

snake = {
    'segment distance': 10,
    'stride length': 30,
    'segment widths': [15, 25, 30, 30, 16, 15, 14, 12, 10, 10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10],
    'eyes': {
        "right eye": {
            'segment index': 0,
            'size': 5,
            'color': (255, 50, 50),
            'offset': (5, 3)
        },
        "left eye": {
            'segment index': 0,
            'size': 5,
            'color': (255, 50, 50),
            'offset': (-5, 3)
        }
    },
    'legs': {"blank1": {
        'segment index': 5,
        'shape': {'lengths': [0, 0], 'widths': [0, 0]},
        'target': (0, 20),
        'offset': (0, 0)},
        "blank2": {
            'segment index': 5,
            'shape': {'lengths': [0, 0], 'widths': [0, 0]},
            'target': (0, 20),
            'offset': (0, 0)# snakes don’t have legs
},'blank3': {
        'segment index': 5,
        'shape': {'lengths': [0, 0], 'widths': [0, 0]},
        'target': (0, 20),
        'offset': (0, 0)},
        "blank4": {
            'segment index': 5,
            'shape': {'lengths': [0, 0], 'widths': [0, 0]},
            'target': (0, 20),
            'offset': (0, 0)# snakes don’t have legs
}}}

gecko = {
    'segment distance': 13,
    'stride length': 45,
    'segment widths': [20, 22, 21, 19, 17, 17, 18, 20, 18, 15, 12, 9, 7, 5],
    'eyes': {
        "right eye": {
            'segment index': 1,
            'size': 8,
            'color': (200, 255, 200),
            'offset': (8, 2)
        },
        "left eye": {
            'segment index': 1,
            'size': 8,
            'color': (200, 255, 200),
            'offset': (-8, 2)
        }
    },
    'legs': {
        "front right": {
            'segment index': 5,
            'shape': {'lengths': [18, 14, 6], 'widths': [10, 8, 6]},
            'target': (35, 25),
            'offset': (18, 0)
        },
        "front left": {
            'segment index': 5,
            'shape': {'lengths': [18, 14, 6], 'widths': [10, 8, 6]},
            'target': (-35, 25),
            'offset': (-18, 0)
        },
        "back right": {
            'segment index': 8,
            'shape': {'lengths': [22, 18, 8], 'widths': [12, 10, 6]},
            'target': (35, 5),
            'offset': (18, 0)
        },
        "back left": {
            'segment index': 8,
            'shape': {'lengths': [22, 18, 8], 'widths': [12, 10, 6]},
            'target': (-35, 5),
            'offset': (-18, 0)
        }
    }
}

shapes = [lisard, frog, fish, snake, gecko]