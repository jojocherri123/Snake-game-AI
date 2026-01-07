# import needed modules
import pygame
import random
import numpy as np

#reset
#gameIteration
#reward
#play(action) -> direction
#iscolosion

pygame.init()
SPEED = 40


class SnakeGameAI:
    def __init__(self):

        # game clock
        self.clock = pygame.time.Clock()

        # screen size
        self.screenx = 800
        self.screeny = 800

        # screen setup
        self.screen = pygame.display.set_mode((self.screenx, self.screeny))
        pygame.display.set_caption("A game about Snakes")

        # colors
        self.blue = (0, 0, 255)
        self.green = (0, 255, 0)
        self.black = (0, 0, 0)
        self.white = (255, 255, 255)
        # score
        self.score = 0
        # font
        self.font = pygame.font.SysFont(None, 50)
        # game state
        self.reset()
        self.frameIteration = 0


    def reset(self):
        # snake variables
        self.snakePosition = [320, 320]
        self.snakeBody = [[320, 320], [300, 320], [280, 320]]
        self.direction = "RIGHT"
        self.changeDirection = self.direction
        # fruit
        self.fruitPosition = self.spawnFruit()
        self.frameIteration = 0
        self.score = 0


    def spawnFruit(self):
        while True:
            x = random.randrange(0, self.screenx, 20)
            y = random.randrange(0, self.screeny, 20)
            fruit = [x, y]
            if fruit not in self.snakeBody:
                return fruit


    def main(self, action):
        self.frameIteration +=1
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

        # if self.changeDirection == 'LEFT' and self.direction != 'RIGHT':
        #     self.direction= 'LEFT'
        # if self.changeDirection == 'RIGHT' and self.direction != 'LEFT':
        #     self.direction = 'RIGHT'
        # if self.changeDirection == 'UP' and self.direction != 'DOWN':
        #     self.direction = 'UP'
        # if self.changeDirection == 'DOWN' and self.direction != 'UP':
        #     self.direction = 'DOWN'

        #[straight, right, left]

        clockWise = ["RIGHT", "DOWN", "LEFT", "UP"]
        idx = clockWise.index(self.direction)

        if np.array_equal(action, [1,0,0]):
            newDir = clockWise[idx] # no change
        elif np.array_equal(action, [0,1,0]):
            nextIndex = (idx + 1) % 4
            newDir = clockWise[nextIndex] # right turn r -> d -> l -> u
        else: # [0,0,1]
            nextIndex = (idx - 1) % 4
            newDir = clockWise[nextIndex] # right turn r -> u -> l -> d

        self.direction = newDir

        if self.direction == "RIGHT":
            self.snakePosition[0] += 20
        elif self.direction == "LEFT":
            self.snakePosition[0] -= 20
        elif self.direction == "UP":
            self.snakePosition[1] -= 20
        elif self.direction == "DOWN":
            self.snakePosition[1] += 20


        self.screen.fill(self.black)
        # draw snake
        for block in self.snakeBody:
            pygame.draw.rect(
                self.screen, self.green,
                pygame.Rect(block[0], block[1], 20, 20))
        # draw fruit
        pygame.draw.rect(
            self.screen, self.blue,
            pygame.Rect(self.fruitPosition[0], self.fruitPosition[1], 20, 20))
        # draw score
        text = self.font.render(f"Score: {self.score}", True, self.white)
        self.screen.blit(text, (0, 0))

        pygame.display.flip()

        self.snakeBody.insert(0, list(self.snakePosition))

        gameOver = False
        # reward -=0.1

        reward=0

        #  collision
        if self.collision() or self.frameIteration > 100*len(self.snakeBody):
            reward -=10
            gameOver = True

            return reward ,gameOver, self.score

        if self.snakePosition == self.fruitPosition:
            self.score += 1
            reward += 10
            self.fruitPosition = self.spawnFruit()
        else:
            self.snakeBody.pop()

        
        self.clock.tick(SPEED)
        return reward ,gameOver, self.score

    def collision(self , pt=None):
        if pt==None:
            pt = self.snakePosition

        if (pt[0] < 0 or
                pt[0] > self.screenx - 20 or
                pt[1] < 0 or
                pt[1] > self.screeny - 20) :
            return True
        # self collision
        for block in self.snakeBody[1:]:
            if block == pt:
                return True
        return False

# running the game
# if __name__ == "__main__":
#     game = SnakeGameAI()

#     while True:
#         reward, gameOver, score = game.main()
        
#         if gameOver == True:
#             break

#     game.main()