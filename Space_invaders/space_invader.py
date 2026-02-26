import pygame 
from pygame import mixer
from pygame.locals import *
from random import randint, choice

pygame.mixer.pre_init(44100,-16,2,512)
mixer.init()
pygame.init()


rec_size=10,10
screen_width,screen_height=600,800
screen=pygame.display.set_mode((screen_width,screen_height))
# rect=pygame.image.load('')

# define fonts for text

font30=pygame.font.SysFont('Constantia',30)
font40=pygame.font.SysFont('Constantia',40)


# Load Sound 
explosion_sound=pygame.mixer.Sound("img/explosion.wav")
explosion_sound.set_volume(0.25)

explosion2_sound=pygame.mixer.Sound("img/explosion2.wav")
explosion_sound.set_volume(0.25)

laser_sound=pygame.mixer.Sound("img/laser.wav")
laser_sound.set_volume(0.25)

clock=pygame.time.Clock()
FPS=60
white=255,255,255
Green=0,255,0
red=255,0,0

background=pygame.image.load('img/bg.png')

def draw_bg():
    screen.blit(background,(0,0))

def draw_text(text,font,text_col,x,y):
    img=font.render(text,True,text_col)
    screen.blit(img,(x,y))


# for enemy
rows=5
cols=5

# for enemy bullets 
enemy_bullet_cooldown=500 #millisecond
enemy_prev_shot=0

countdown=3

game_over=0  # 0 is no game over, 1 means player has won, -1 means lost
last_count=pygame.time.get_ticks()

# create spaceship class
 
#  we are using x,y as input because , we can give custom postion to enemy spaceships , not only for player's spaceship

class Spaceship(pygame.sprite.Sprite):
    def __init__(self, x,y,health):
        pygame.sprite.Sprite.__init__(self)
        self.image=pygame.image.load("img/spaceship.png")
        self.rect=self.image.get_rect()
        self.rect.center=[x,y]
        self.health_start=health
        self.health_remaining=health
        self.last_shot=pygame.time.get_ticks()
    
    def update(self):
        speed=8
        cooldown=500   #millisecond
        game_over=0
        
        key=pygame.key.get_pressed()
        if key[pygame.K_LEFT]:
            if self.rect.left>=0:
                self.rect.x-=speed
        if key[pygame.K_RIGHT]:
            if self.rect.right<=screen_width:
                self.rect.x+=speed

        # record time
        time_now=pygame.time.get_ticks()
        # Shooting 
        if key[pygame.K_SPACE] and time_now-self.last_shot>cooldown:
            laser_sound.play()
            bullet=Bullets(self.rect.centerx, self.rect.top)
            bullet_group.add(bullet)
            self.last_shot=time_now


        # Creating Mask from image (only main part of the image and ignore the transparent bg of image)

        self.mask=pygame.mask.from_surface(self.image)

        # Health Bar
        pygame.draw.rect(screen,red,(self.rect.x,(self.rect.bottom+10),self.rect.width,15))
        if self.health_remaining>0:
            pygame.draw.rect(screen,Green,(self.rect.x,(self.rect.bottom+10),int(self.rect.width*(self.health_remaining/self.health_start)),15))
        
        elif self.health_remaining<=0:
            explosion=Explosion(self.rect.centerx,self.rect.centery,3)
            explosion_group.add(explosion)
            self.kill()
            game_over=-1
        return game_over
            

        



# BULLETs
class Bullets(pygame.sprite.Sprite):
    def __init__(self,x,y):
        pygame.sprite.Sprite.__init__(self)
        self.image=pygame.image.load('img/bullet.png')
        self.rect=self.image.get_rect()
        self.rect.center=[x,y]

    def update(self):
        self.rect.y-=5
        if self.rect.bottom<0:
            self.kill()

        if pygame.sprite.spritecollide(self,Enemy_group,True):
            self.kill()
            explosion_sound.play()
            explosion=Explosion(self.rect.centerx,self.rect.centery,2)
            explosion_group.add(explosion)




class Enemy(pygame.sprite.Sprite):
    def __init__(self,x,y):
        pygame.sprite.Sprite.__init__(self)
        self.image=pygame.image.load('img/alien'+str(randint(1,5))+'.png')
        self.rect=self.image.get_rect()
        self.rect.center=[x,y]
        self.move_direction=1
        self.move_counter=0
    def update(self):
        self.rect.x+=self.move_direction
        self.move_counter+=1
        if abs(self.move_counter)>75:
            self.move_direction*=-1
            self.move_counter*=self.move_direction

                

class Enemy_bullets(pygame.sprite.Sprite):
    def __init__(self,x,y):
        pygame.sprite.Sprite.__init__(self)
        self.image=pygame.image.load('img/alien_bullet.png')
        self.rect=self.image.get_rect()
        self.rect.center=[x,y]

    def update(self):
        self.rect.y+=2
        if self.rect.top>screen_height:
            self.kill()

        if pygame.sprite.spritecollide(self,Spaceship_group,False,pygame.sprite.collide_mask):
            # for pixel perfect collion using mask
            explosion2_sound.play()
            # reduce spaceship health
            self.kill()
            player.health_remaining-=1
            explosion=Explosion(self.rect.centerx,self.rect.centery,1)
            explosion_group.add(explosion)


            

class Explosion(pygame.sprite.Sprite):
    def __init__(self, x,y,size):
        pygame.sprite.Sprite.__init__(self)
        self.images=[]
        for img in range(1,6):
            img=pygame.image.load(f"img/exp"+str(img)+".png")
            if size==1:
                img=pygame.transform.scale(img,(20,20))
            if size==2:
                img=pygame.transform.scale(img,(40,40))
            if size==3:
                img=pygame.transform.scale(img,(160,160))
            self.images.append(img)
            # image explosion(which explosion is happening)
        self.index=0
        self.image=self.images[self.index]
        self.rect=self.image.get_rect()
        self.rect.center=[x,y]
        self.counter=0 #speed of explosion

    def update(self):
        explosion_speed=3
        # update explosion animation
        self.counter+=1
        if self.counter>=explosion_speed and self.index<len(self.images)-1:
            self.counter=0
            self.index+=1
            self.image=self.images[self.index]

        # delete explosion after animation is completed

        if self.index >=len(self.images)-1 and self.counter>=explosion_speed:
            self.kill()


        



#  we will be using this grp to display mutiple spaceships 

Spaceship_group=pygame.sprite.Group()
bullet_group=pygame.sprite.Group()
Enemy_group=pygame.sprite.Group()
Enemy_bullets_group=pygame.sprite.Group()
explosion_group=pygame.sprite.Group()


# Create Enemy

def create_enemy():
    for row in range(rows):
        for item in range(cols):
            enemy=Enemy(100+item*100,100+row*70)
            Enemy_group.add(enemy)

create_enemy()


# Creating a Player

player=Spaceship(int(screen_width/2), screen_height-100,3)
Spaceship_group.add(player)


running =True
while running:
    clock.tick(FPS)
    
    draw_bg()
    if countdown==0:


        time_now=pygame.time.get_ticks()
        if time_now-enemy_prev_shot>enemy_bullet_cooldown and len(Enemy_bullets_group)<8 and len(Enemy_group)>0:
            attacking_enemy=choice(Enemy_group.sprites())
            enemy_bullet=Enemy_bullets(attacking_enemy.rect.centerx,attacking_enemy.rect.bottom)
            Enemy_bullets_group.add(enemy_bullet)
            enemy_prev_shot=time_now

        #  If all the enemies dies
        if len(Enemy_group)==0:
            game_over=1

        if game_over==0:

        
            game_over=Spaceship.update(player)
            bullet_group.update()
            Enemy_group.update()
            Enemy_bullets_group.update()
        else:
            if game_over==-1:
                draw_text("GAME OVER!",font40,white,int(screen_width/2 -110),int(screen_height/2 +50))
            if game_over==1:
                draw_text("YOU WIN!",font40,white,int(screen_width/2 -110),int(screen_height/2 +50))

    if countdown>0:
        draw_text("Get Ready!",font40,white,int(screen_width/2 -110),int(screen_height/2 +50))
        draw_text(str(countdown),font40,white,int(screen_width/2 -10),int(screen_height/2 +100))
        count_timer=pygame.time.get_ticks()
        if count_timer-last_count>1000:
            countdown-=1
            last_count=count_timer



    explosion_group.update()
    
    Spaceship_group.draw(screen)
    bullet_group.draw(screen)
    Enemy_group.draw(screen)
    Enemy_bullets_group.draw(screen)
    explosion_group.draw(screen)

    pygame.display.update()

    for event in pygame.event.get():
        if event.type==QUIT:
            running=False
        # print(event)
pygame.quit()
