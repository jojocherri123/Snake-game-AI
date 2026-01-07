import torch
import random
import numpy as np
from collections import deque
from python_snake import SnakeGameAI
from model import LinearQNet, Qtrainer
from helper import plot


MAX_MEMORY = 100_000
BATCH_SIZE = 1000
LR = 0.001



class Agent():
    def __init__(self):
        self.numberOfGames = 0
        self.epsilon = 0 # parameter to control the randomness
        self.gamma = 0.9 # discount rate
        self.memory = deque(maxlen=MAX_MEMORY) #popleft if exceeded memory
        
        # TODO: model, trainer
        self.model = LinearQNet(11, 256, 3)
        self.model.load()   # 👈 ADD THIS
        self.trainer = Qtrainer(self.model, LR, self.gamma)


    def getState(self, game):
        head = game.snakePosition
        point_l = (head[0] - 20, head[1])
        point_r = (head[0] + 20, head[1])
        point_u = (head[0], head[1] - 20)
        point_d = (head[0], head[1] + 20)
        
        dir_l = game.direction == "LEFT"
        dir_r = game.direction == "RIGHT"
        dir_u = game.direction == "UP"
        dir_d = game.direction == "DOWN"

        state = [
            # Danger straight
            (dir_r and game.collision(point_r)) or 
            (dir_l and game.collision(point_l)) or 
            (dir_u and game.collision(point_u)) or 
            (dir_d and game.collision(point_d)),

            # Danger right
            (dir_u and game.collision(point_r)) or 
            (dir_d and game.collision(point_l)) or 
            (dir_l and game.collision(point_u)) or 
            (dir_r and game.collision(point_d)),

            # Danger left
            (dir_d and game.collision(point_r)) or 
            (dir_u and game.collision(point_l)) or 
            (dir_r and game.collision(point_u)) or 
            (dir_l and game.collision(point_d)),
            
            # Move direction
            dir_l,
            dir_r,
            dir_u,
            dir_d,
            
            # Food location 
            game.fruitPosition[0] < game.snakePosition[0],  # food left
            game.fruitPosition[0] > game.snakePosition[0],  # food right
            game.fruitPosition[1] < game.snakePosition[1],  # food up
            game.fruitPosition[1] > game.snakePosition[1]  # food down
            ]
        return np.array(state, dtype=int)

    def remember(self, state, action, reward, nextState, done):
        self.memory.append((state, action, reward, nextState, done)) # popleft if max memory exceeded

    def trainLongMemory(self):
        if len(self.memory) > BATCH_SIZE:
            miniSample = random.sample(self.memory, BATCH_SIZE) # list of tuples 
        else:
            miniSample = self.memory
        states, actions, rewards, nextStates, dones = zip(*miniSample)
        self.trainer.trainStep(states, actions, rewards, nextStates, dones)


    def trainShortMemory(self, state, action, reward, nextState, done):
        self.trainer.trainStep(state, action, reward, nextState, done)

    def getAction(self, state):
        #random moves: tradeoff exploration / exploitation
        self.epsilon = 100 - self.numberOfGames
        finalMove = [0,0,0]

        if random.randint(0,200) < self.epsilon:
            move = random.randint(0,2)
            finalMove[move] = 1
        else:
            state0 = torch.tensor(state,dtype=torch.float)
            prediction = self.model(state0)
            move = torch.argmax(prediction).item()
            finalMove[move] = 1

        return finalMove

def train():
    plotScores = []
    plotMeanScores = []
    totalScore = 0
    record = 0
    agent = Agent()
    game = SnakeGameAI()
    while True:

        # get old state of the current state
        stateOld = agent.getState(game)

        #get move
        finalMove = agent.getAction(stateOld)

        #perform move and get new state
        reward, done, score = game.main(finalMove)
        stateNew = agent.getState(game)

        #train short memory
        agent.trainShortMemory(stateOld, finalMove, reward, stateNew, done)

        #remember
        agent.remember(stateOld, finalMove, reward, stateNew, done)

        if done:
            #train the long memory, plot result
            game.reset()
            agent.numberOfGames +=1
            agent.trainLongMemory()

            if score > record:
                record = score
                agent.model.save()

            print("Game", agent.numberOfGames, "Score", score, "Record", record)
            
            plotScores.append(score)
            totalScore+=score
            meanScore = totalScore / agent.numberOfGames
            plotMeanScores.append(meanScore)
            plot(plotScores, plotMeanScores)

if __name__ == '__main__':
    train()
