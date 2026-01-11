#!/usr/bin/env python3
# -*- coding: utf-8 -*

"""
An AI player for Othello. This is the template file that you need to complete.

@author: Afsana Rahman & Max Chen @ Columbia Engineering's Summer High School Academic Program for Engineers (with contributions from Joonsoo Lee)
"""

import random
import sys
import time
import math
import heapq

# You can use the functions in othello_shared to write your AI 
from othello_shared import find_lines, get_possible_moves, get_score, play_move

def pieces_placed(board, dimension, color):
  count = 0
  for i in range(dimension):
    for j in range(dimension):
      if board[i][j] == color:
        count += 1
  return count

def cornerCount(board, dimension, color):
  count = 0
  if (board[0][dimension - 1] == color):
    count += 1
  elif (board[0][0] == color):
    count += 1
  elif (board[dimension - 1][0] == color):
    count += 1
  elif (board[dimension - 1][dimension - 1]):
    count += 1
  return count

def edgeCount(board, dimension, color):
  count = 0
  for j in range(dimension):
    if board[0][j] == color or board[dimension - 1][j] == color:
      count += 1
  for i in range(dimension):
    if board[i][0] == color or board[i][dimension - 1] == color:
      count += 1
  return count

def midCount(board, dimension, color):
  count = 0
  for i in range(0, 3):
    for j in range(0, 3):
      if board[(dimension // 2) - 2 + i][(dimension // 2) - 2 + j] == color:
        count += 1
  return count

def innerCount(board, dimension, color):
  count = 0
  for i in range(1, dimension - 1):
    if board[i][1] == color or board[i][dimension - 2] == color:
      count += 1
  for j in range(1, dimension - 1):
    if board[1][j] == color or board[dimension - 2][j] == color:
      count += 1
  return count

def gameStage(board, dimension):
  count = 0
  for i in board:
    if i != 0:
      count += 1
  if count < 16:
    return 1
  elif count < 30:
    return 2
  else:
    return 3
    
# change to compute u
def compute_evaluation(board, color, opp = False):
  opp_color = 1 if color == 2 else 2
  utility = 0
  if color == 1:
    if gameStage(board, 8) == 1:
      utility -= 2 * pieces_placed(board, 8, color)
      utility += 7 * midCount(board, 8, color)
      utility += 20 * edgeCount(board, 8, color)
    elif gameStage(board, 8) == 2:
      utility += 1 * get_score(board)[0] - get_score(board)[1]
      utility += 5 * midCount(board, 8, color)
      utility += 15 * edgeCount(board, 8, color)
      utility -= 4 * innerCount(board, 8, color)
    elif gameStage(board, 8) == 3:
      utility += 5 * get_score(board)[0] - get_score(board)[1]
      utility += 4 * midCount(board, 8, color)
      utility += 20 * edgeCount(board, 8, color)
      utility -= 3 * innerCount(board, 8, color)
    utility += 250 * cornerCount(board, 8, color)
    utility -= 150 * cornerCount(board, 8, opp_color)
    utility -= 20 * edgeCount(board, 8, opp_color)
    

  elif color == 2:
    opp_color = 1 if color == 2 else 2
    utility = 0
    if gameStage(board, 8) == 1:
      utility -= 2 * pieces_placed(board, 8, color)
      utility += 6 * midCount(board, 8, color)
      utility += 20 * edgeCount(board, 8, color)
    elif gameStage(board, 8) == 2:
      utility += 1 * get_score(board)[1] - get_score(board)[0]
      utility += 5 * midCount(board, 8, color)
    elif gameStage(board, 8) == 3:
      utility += 5 * get_score(board)[1] - get_score(board)[0]
      utility += 4 * midCount(board, 8, color)
    utility += 250 * cornerCount(board, 8, color)
    utility -= 150 * cornerCount(board, 8, opp_color)
    utility -= 20 * edgeCount(board, 8, opp_color)
    
  return utility

def compute_utility(board, color):
  if color == 1:
    utility = get_score(board)[0] - get_score(board)[1]
  elif color == 2:
    utility = get_score(board)[1] - get_score(board)[0]

  return utility
    
############ ALPHA-BETA PRUNING #####################

def alphabeta_min_node(board, color, alpha, beta, level, limit): 
  opp_color = 1 if color == 2 else 2
  actions = get_possible_moves(board, opp_color)
  if(level >= limit):
    return compute_evaluation(board, color, True)
  if(actions == None):
    return compute_utility(board, color)
  minimum = math.inf
  
  heap = []
  heapq.heapify(heap)
   #create heap first loop insert (board, negative heuristic) second loop everything else
  for i in actions:
    newBoard = play_move(board, opp_color, i[0], i[1])
    heapq.heappush(heap, (-1 * compute_evaluation(newBoard, color, True), newBoard))

  while heap:
    x = alphabeta_max_node(heapq.heappop(heap)[1], color, alpha, beta, level + 1, limit)
    minimum = min(minimum, x)
    if minimum <= alpha:
      return minimum
    beta = min(beta, x)

  return minimum

#alphabeta_max_node(board, color, alpha, beta, level, limit)
def alphabeta_max_node(board, color, alpha, beta, level, limit):
  actions = get_possible_moves(board, color)
  if(level >= limit):
    return compute_evaluation(board, color)
  if(actions == None):
    return compute_utility(board, color)
  maximum = - math.inf
  heap = []
  heapq.heapify(heap)
   #create heap first loop insert (board, negative heuristic) second loop everything else
  for i in actions:
    newBoard = play_move(board, color, i[0], i[1])
    heapq.heappush(heap, (-1 * compute_evaluation(newBoard, color), newBoard))

  while heap:
    x = alphabeta_min_node(heapq.heappop(heap)[1], color, alpha, beta, level + 1, limit)
    maximum = max(maximum, x)
    if maximum >= beta:
      return maximum
    alpha = max(alpha, x)
    
  return maximum

def select_move_alphabeta(board, color): 
  alpha = - math.inf
  beta = math.inf
  actions = get_possible_moves(board, color)
  maximum = - math.inf
  row = -1
  column = -1 
  for i in actions:
    newBoard = play_move(board, color, i[0], i[1])
    if(len(actions) >= 3 and gameStage(board, 8) <= 2):
      x = alphabeta_min_node(newBoard, color, alpha, beta, 1, 4)
    elif(len(actions) >= 3 and gameStage(board, 8) == 3):
      x = alphabeta_min_node(newBoard, color, alpha, beta, 1, 3)
    else:
      x = alphabeta_min_node(newBoard, color, alpha, beta, 1, len(actions))
    if maximum < x:
        maximum = x
        row = i[0]
        column = i[1]
  return row, column


####################################################
def run_ai():
    """
    This function establishes communication with the game manager. 
    It first introduces itself and receives its color. 
    Then it repeatedly receives the current score and current board state
    until the game is over. 
    """
    print("Minimax AI") # First line is the name of this AI  
    color = int(input()) # Then we read the color: 1 for dark (goes first), 
                         # 2 for light. 

    while True: # This is the main loop 
        # Read in the current game status, for example:
        # "SCORE 2 2" or "FINAL 33 31" if the game is over.
        # The first number is the score for player 1 (dark), the second for player 2 (light)
        next_input = input() 
        status, dark_score_s, light_score_s = next_input.strip().split()
        dark_score = int(dark_score_s)
        light_score = int(light_score_s)

        if status == "FINAL": # Game is over. 
            print 
        else: 
            board = eval(input()) # Read in the input and turn it into a Python
                                  # object. The format is a list of rows. The 
                                  # squares in each row are represented by 
                                  # 0 : empty square
                                  # 1 : dark disk (player 1)
                                  # 2 : light disk (player 2)
                    
            # Select the move and send it to the manager 
            movei, movej = select_move_alphabeta(board, color)
            #movei, movej = select_move_alphabeta(board, color)
            print("{} {}".format(movei, movej)) 


if __name__ == "__main__":
    run_ai()