import pyxel


class Background:
    NUM_STARS = 100 #星の数
    
    def __init__(self, game):
        self.game = game
        self.stars = []
        
        for _ in range(self.NUM_STARS):
            x = pyxel.rndi(0, pyxel.width - 1)
            y = pyxel.rndi(0, pyxel.height - 1)
            vy = pyxel.rndf(1, 2.5)
            self.stars.append((x, y, vy))
        self.game.background = self    
            
    def update(self):
        for i, (x, y, vy) in enumerate(self.stars):
            y += vy
            if y >= pyxel.height:
                y -= pyxel.height
            self.stars[i] = (x, y, vy)

    def draw(self):
        if self.game.scene != self.game.SCENE_TITLE:
            pyxel.blt(0, 0, 1, 0, 0, 120, 160)
            
        for x, y, speed in self.stars:
            color = 12 if speed > 1.8 else 5
            pyxel.pset(x, y, color)
               
            
class Player:
    SHOT_INTERVAL = 5
    def __init__(self, game, x, y):
        self.game = game
        self.x = x
        self.y = y
        self.shot_timer = 0
        self.game.player =self 
        self.hit_area = (1, 1, 6, 6)  
    
    def add_damage(self):
        
        pyxel.play(3, 11)
        
        Blast(self.game, self.x-4, self.y-4)
        
        self.game.player = None
        
        self.game.change_scene(Game.SCENE_GAMEOVER)
        
    def update(self):
        if pyxel.btn(pyxel.KEY_SPACE) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_B):
            if self.shot_timer == 0:
                Bullet(self.game, Bullet.SIDE_PLAYER, self.x-2, self.y-3, -90, 5, (2, 1, 4, 6))
                pyxel.play(3, 10)
                self.shot_timer = Player.SHOT_INTERVAL
            else:
                self.shot_timer -= 1
                
        if pyxel.btn(pyxel.KEY_LEFT) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_DPAD_LEFT):
            self.x -= 2
            if self.x < 0:
                self.x = 0
        if pyxel.btn(pyxel.KEY_RIGHT) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_DPAD_RIGHT):
            self.x += 2
            if self.x > pyxel.width - 7:
                self.x = pyxel.width - 8
        if pyxel.btn(pyxel.KEY_UP) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_DPAD_UP):
            self.y -= 2
            if self.y < 0:
                self.y = 0
        if pyxel.btn(pyxel.KEY_DOWN) or pyxel.btn(pyxel.GAMEPAD1_BUTTON_DPAD_DOWN):
            self.y += 2
            if self.y > pyxel.height - 7:
                self.y = pyxel.height - 8
            
    def draw(self):
        pyxel.blt(
            self.x,
            self.y,
            0,
            32,
            0,
            8,
            8,
            0
        )
        
class Enemy:
    KIND_A = 0
    KIND_B = 1
    KIND_C = 2
    
    def __init__(self, game, kind, level, x, y, armor):
        self.game = game
        self.kind = kind
        self.level = level
        self.x = x
        self.y = y
        self.armor = armor
        self.life_time = 0
        self.hit_area = (0, 0, 7, 7)
        self.is_damaged = False
        self.game.enemies.append(self)
    
    def calculate_player_angle(self):
        player = self.game.player
        if player is None:
            return 90
        else:
            return pyxel.atan2(player.y - self.y, player.x - self.x)
        
    def add_damage(self):
        if self.armor > 0:
            self.armor -= 1
            pyxel.play(3,12, resume = True)
            self.is_damaged = True
        else:
            Blast(self.game, self.x+4, self.y+4)
            if self in self.game.enemies:
                self.game.enemies.remove(self)
            self.game.score += self.level*10
            pyxel.play(3, 13, resume = True)
    
        
    def update(self):
        self.life_time += 1
        
        if self.kind == Enemy.KIND_A:
            self.y += 1.2
            if self.life_time%50 == 0:
                player_angle = self.calculate_player_angle()
                Bullet(self.game, Bullet.SIDE_ENEMY, self.x, self.y, player_angle, 2, (2, 2, 5, 5))
        
        elif self.kind == Enemy.KIND_B:
            self.y += 1
            if self.life_time//30 % 2 == 0:
                self.x += 1.2
            else:
                self.x -= 1.2
                
        elif self.kind == Enemy.KIND_C:
            self.y += 0.8
            if self.life_time%40 == 0:
                for i in range(4):
                    Bullet(self.game, Bullet.SIDE_ENEMY, self.x, self.y, 45*i + 22, 2, (2, 2, 5, 5))
            
        if self.y >= pyxel.height:
            if self in self.game.enemies:
                self.game.enemies.remove(self)
    
    def draw(self):
        if self.is_damaged:
            for i in range(1, 15):
                pyxel.pal(i, 15)
            pyxel.blt(self.x, self.y, 0, self.kind*8 + 8, 0, 8, 8, 0)
            pyxel.pal()
            self.is_damaged = False
        else:   
            if self.kind == Enemy.KIND_A:
                pyxel.blt(
                    self.x,
                    self.y,
                    0,
                    16,
                    0,
                    8,
                    8,
                    0
                )
            elif self.kind == Enemy.KIND_B:
                pyxel.blt(
                    self.x,
                    self.y,
                    0,
                    24,
                    0,
                    8,
                    8,
                    0
                )
            elif self.kind == Enemy.KIND_C:
                pyxel.blt(
                    self.x,
                    self.y,
                    0,
                    8,
                    0,
                    8,
                    8,
                    0
                )

                
class Bullet:
    SIDE_PLAYER = 0
    SIDE_ENEMY = 1
    def __init__(self, game, side, x, y, angle, speed, hit_area):
        self.game = game
        self.side = side
        self.hit_area = hit_area
        self.x = x
        self.y = y
        self.vx = pyxel.cos(angle)*speed
        self.vy = pyxel.sin(angle)*speed
        
        if self.side == Bullet.SIDE_PLAYER:
            self.game.player_bullets.append(self)
        else:
            self.game.enemy_bullets.append(self)
    
    def add_damage(self):
        
        
        
        if self.side == Bullet.SIDE_PLAYER:
            if self in self.game.player_bullets:
                self.game.player_bullets.remove(self)
        else:
            if self in self.game.player_bullets:
                self.game.enemy_bullets.remove(self)
        
            
    def update(self):
        self.x += self.vx
        self.y += self.vy
        
        if self.side == Bullet.SIDE_PLAYER:
            if self.y < -8:
                if self in self.game.player_bullets:
                    self.game.player_bullets.remove(self)
        else:
            if self.y > pyxel.height :
                if self in self.game.enemy_bullets:
                    self.game.enemy_bullets.remove(self)
            if self.x < -8 or self.x > pyxel.width:
                if self in self.game.enemy_bullets:
                    self.game.enemy_bullets.remove(self)
            
        
    def draw(self):
        src_x = 40 if self.side == Bullet.SIDE_PLAYER else 48
        pyxel.blt(self.x, self.y, 0, src_x, 0, 8, 8, 0)
            
def check_collision(entity1, entity2):
    #　実体１の衝突判定区域設定
    entity1_x1 = entity1.x + entity1.hit_area[0]
    entity1_y1 = entity1.y + entity1.hit_area[1]
    entity1_x2 = entity1.x + entity1.hit_area[2]
    entity1_y2 = entity1.y + entity1.hit_area[3]
    #  実体2の衝突判定区域設定
    entity2_x1 = entity2.x + entity2.hit_area[0]
    entity2_y1 = entity2.y + entity2.hit_area[1]
    entity2_x2 = entity2.x + entity2.hit_area[2]
    entity2_y2 = entity2.y + entity2.hit_area[3]
    
    #衝突条件
    if entity1_x1  > entity2_x2:
        return False
    if entity1_x2 < entity2_x1:
        return False
    if entity1_y1 > entity2_y2:
        return False
    if entity1_y2 < entity2_y1:
        return False
    
    return True

class Blast:
    START_RADUS = 1
    END_RADIUS = 8
    
    def __init__(self, game, x, y):
        self.game = game
        self.x = x
        self.y = y
        self.radius = Blast.START_RADUS
        
        
        self.game.blasts.append(self)
        
    def update(self):
         self.radius += 1
         if self.radius > Blast.END_RADIUS:
             self.game.blasts.remove(self)
             
    def draw(self):
        pyxel.circ(self.x, self.y, self.radius, 7)
        pyxel.circb(self.x, self.y, self.radius, 10)
        
        

class Game:
    
    SCENE_TITLE = 0
    SCENE_PLAY = 1
    SCENE_GAMEOVER = 2
    SCENE_GAMECLEAR = 3
    
    
    def __init__(self):
        pyxel.init(120, 160, title = "Space Hero")
        pyxel.load("my_resource.pyxres")
        self.score = 0
        self.scene = None
        self.play_time = 0
        self.background = None
        self.player = None
        self.blasts = []
        self.enemies = []
        self.player_bullets= []
        self.enemy_bullets= []
        Background(self) #背景クラスのコンストラクタを動かして、self.backgroundにアクセスするための初期値を決める
        self.change_scene(Game.SCENE_TITLE)
        pyxel.run(self.update, self.draw)
        
    def change_scene(self, scene):
        self.scene = scene
        if self.scene == Game.SCENE_TITLE:
            self.player = None
            pyxel.playm(0, loop = True)
            
        elif self.scene == Game.SCENE_PLAY:
            Player(self, pyxel.width/2-4, pyxel.height-16)
            self.score = 0
            pyxel.playm(1, loop = True)
            
            
        elif self.scene == Game.SCENE_GAMEOVER:
            self.player = None
            pyxel.playm(2)
            self.display_timer = 90
            
        elif self.scene == Game.SCENE_GAMECLEAR:
            self.player = None
            pyxel.playm(3)
            self.display_timer = 90
            
        
    def update(self):
        if self.scene != Game.SCENE_GAMEOVER:
            self.background.update()
        
        if self.player is not None:
            self.player.update()
            for bullet in self.player_bullets.copy():
                bullet.update()
                for enemy in self.enemies.copy():
                    if check_collision(bullet, enemy):
                        enemy.add_damage()
                        bullet.add_damage()
                
            
        for enemy in self.enemies.copy():
            enemy.update()
            if self.player is not None and check_collision(self.player, enemy):
                self.player.add_damage()
            
        #タイトル画面
        if self.scene == Game.SCENE_TITLE:
            if pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.GAMEPAD1_BUTTON_X):
                pyxel.stop()
                self.change_scene(Game.SCENE_PLAY)
                self.play_time = 0
                self.enemies.clear()
                self.player_bullets.clear()
                self.enemy_bullets.clear()
                self.blasts.clear()
                
        #プレイ画面        
        elif self.scene == Game.SCENE_PLAY:
            
            #敵を生成する
            
            self.play_time += 1
            self.level = self.play_time//450 + 1
            spawn_interval = max(60 - self.level*10, 10)
            if self.play_time % spawn_interval == 0:
                kind = pyxel.rndi(Enemy.KIND_A, Enemy.KIND_C)
                Enemy(self, kind, self.level, pyxel.rndi(0, pyxel.width-8), -8, pyxel.rndi(1, 2))
                
            for bullet in self.enemy_bullets.copy():
                bullet.update()
                if self.player is not None and check_collision(self.player, bullet):
                    self.player.add_damage()
                    bullet.add_damage()
                    
            #クリア条件
            
            if self.score >= 1000:
                self.change_scene(Game.SCENE_GAMECLEAR)
                
            for blast in self.blasts.copy():
                blast.update()
            
                
        #ゲームオーバー画面        
        elif self.scene == Game.SCENE_GAMEOVER:
            
            for blast in self.blasts.copy():
                blast.update()
            
            self.enemies.clear()
            self.player_bullets.clear()
            self.enemy_bullets.clear()
            
            if self.display_timer > 0:
                self.display_timer -= 1
            else:
                pyxel.stop()
                self.change_scene(Game.SCENE_TITLE)
                
        # GAME CLEAR画面
               
        elif self.scene == Game.SCENE_GAMECLEAR:
            
            self.enemies.clear()
            self.player_bullets.clear()
            self.enemy_bullets.clear()
            if self.display_timer>0:
                self.display_timer -= 1
            else:
                pyxel.stop()
                self.change_scene(Game.SCENE_TITLE)
    
    def draw(self):
        pyxel.cls(0)
        self.background.draw()
        pyxel.text(39, 4, f"SCORE {self.score:5}",7)
        
        for enemy in self.enemies.copy():
            enemy.draw()
        
        if self.scene == Game.SCENE_TITLE:
            pyxel.blt(0, 18, 2, 0, 0, 120, 120, 2)
            pyxel.text(5, 148, "-PRESS ENTER / TAP X BUTTON-", 6)
        elif self.scene == Game.SCENE_PLAY:
            for bullet in self.enemy_bullets.copy():
                bullet.draw()
                
            for blast in self.blasts.copy():
                blast.draw()
                
        elif self.scene == Game.SCENE_GAMEOVER:
            pyxel.text(pyxel.width/2 -15, pyxel.height/2, "Game Over", 8 )
            for blast in self.blasts.copy():
                blast.draw()
                
            
        elif self.scene == Game.SCENE_GAMECLEAR:
            pyxel.text(pyxel.width/2 -30, pyxel.height/2, "Game Complete!!!", 8)
            
        if self.player is not None:
            self.player.draw()
            for bullet in self.player_bullets.copy():
                bullet.draw()
                
    
Game()

        
        