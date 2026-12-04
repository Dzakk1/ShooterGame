from pygame import *
from random import *
from time import time as timer


# mengatur background
win_width = 700
win_height = 500
window = display.set_mode((win_width, win_height))
display.set_caption("Shooter Game")
background = transform.scale(image.load("galaxy.jpg"), (win_width, win_height))


# musik
mixer.init()
mixer.music.load('space.ogg')
mixer.music.play()
fire_sound = mixer.Sound('fire.ogg')


# mengatur font
font.init()
font2 = font.Font(None, 36)


# variable counter
score = 0
lost = 0


# timer
clock = time.Clock()
FPS = 40


# class gamesprite
class GameSprite(sprite.Sprite):
    def __init__(self, player_image, player_x, player_y, size_x, size_y, player_speed):
        sprite.Sprite.__init__(self)
        self.image = transform.scale(image.load(player_image), (size_x, size_y))
        self.speed = player_speed

        self.rect = self.image.get_rect()
        self.rect.x = player_x
        self.rect.y = player_y


    def reset(self):
        window.blit(self.image, (self.rect.x, self.rect.y))


# class player
class Player(GameSprite):
    def update(self):
        keys = key.get_pressed()
        if keys[K_LEFT] and self.rect.x > 5:
            self.rect.x -= self.speed
        if keys[K_RIGHT] and self.rect.x < win_width - 80:
            self.rect.x += self.speed

    def fire(self):
        bullet = Bullet('pelor1.jpeg', self.rect.centerx, self.rect.top, 25, 35, -15)
        bullets.add(bullet)



# class musuh biasa
class Enemy(GameSprite):
    def update(self):
        self.rect.y += self.speed
        global lost

        if self.rect.y > win_height:
            self.rect.x = randint(80, win_width - 80)
            self.rect.y = 0
            lost = lost + 1


# class peluru
class Bullet(GameSprite):
    def update(self):
        self.rect.y += self.speed
        if self.rect.y < 0:
            self.kill()

# class BOSS (punya sisa nyawa / HP)
class Boss(GameSprite):
    def __init__(self, player_image, player_x, player_y, size_x, size_y, player_speed, hp):
        super().__init__(player_image, player_x, player_y, size_x, size_y, player_speed)
        self.max_hp = hp    # nyawa penuh
        self.hp = hp        # sisa nyawa saat ini


    def update(self):
        # boss bergerak kiri-kanan, berbalik arah saat menyentuh tepi layar
        self.rect.x += self.speed
        if self.rect.x <= 0 or self.rect.right >= win_width:
            self.speed = -self.speed


    def hit(self):
        # dipanggil setiap kali boss kena peluru
        self.hp -= 1
        if self.hp <= 0:
            self.kill()


    def draw_hp(self):
        # health bar di atas boss: merah = nyawa hilang, hijau = sisa nyawa
        bar_x = self.rect.x
        bar_y = self.rect.y - 15
        bar_w = self.rect.width
        draw.rect(window, (150, 0, 0), (bar_x, bar_y, bar_w, 10))
        sisa_w = int(bar_w * self.hp / self.max_hp)
        draw.rect(window, (0, 200, 0), (bar_x, bar_y, sisa_w, 10))
        draw.rect(window, (255, 255, 255), (bar_x, bar_y, bar_w, 10), 1)  # garis tepi

# membuat objek
ship = Player('rocket.png', 5, win_height - 100, 80, 100, 10)


# membuat grup monsters
monsters = sprite.Group()
for i in range(1, 6):
    monster = Enemy('ufo.png', randint(80, win_width - 80), -40, 80, 50, randint(1, 5))
    monsters.add(monster)


# grup boss (awalnya kosong, boss muncul saat skor tercapai)
bosses = sprite.Group()
boss_score = 5          # skor yang memunculkan boss
boss_hp = 10            # nyawa boss
boss_spawned = False    # boss sudah pernah muncul?


# membuat grup peluru
bullets = sprite.Group()


# variable kalah
max_lost = 15


# objek teks menang-kalah
font1 = font.Font(None, 50)
win = font1.render('Boss Dikalahkan! You Win!!!', True, (46, 160, 250))
lose = font1.render('Yahh Kamu Kalah...', True, (200, 0, 0))


# variable reload
reload = False
num_fire = 0

# program utama
run = True
finish = False

while run:

    if not finish:
        window.blit(background, (0, 0))

        # teks skor & musuh yang lewat
        txt_lose = font2.render("Missed:" + str(lost), 1, (255, 255, 255))
        window.blit(txt_lose, (10, 50))
        txt_score = font2.render("Score:" + str(score), 1, (255, 255, 255))
        window.blit(txt_score, (10, 20))


        # memunculkan boss saat skor tercapai (hanya sekali)
        if score >= boss_score and not boss_spawned:
            boss = Boss('asteroid.png', 275, 20, 150, 100, 3, boss_hp)
            bosses.add(boss)
            boss_spawned = True


        # menampilkan player
        ship.reset()
        ship.update()


        # menampilkan musuh biasa
        monsters.draw(window)
        monsters.update()


        # menampilkan peluru
        bullets.draw(window)
        bullets.update()


        # menampilkan boss + health bar + teks sisa nyawa
        bosses.draw(window)
        bosses.update()
        for b in bosses:
            b.draw_hp()
            txt_boss = font2.render("Boss HP: " + str(b.hp) + "/" + str(b.max_hp), 1, (255, 100, 100))
            window.blit(txt_boss, (win_width - 200, 20))


        # peluru menabrak musuh biasa
        collide = sprite.groupcollide(bullets, monsters, True, True)
        for c in collide:
            score += 1
            monster = Enemy('ufo.png', randint(80, win_width - 80), -40, 80, 50, randint(1, 5))
            monsters.add(monster)


        # peluru menabrak boss: peluru hilang, boss HANYA berkurang nyawanya
        boss_hits = sprite.groupcollide(bullets, bosses, True, False)
        for peluru, daftar_boss in boss_hits.items():
            for b in daftar_boss:
                b.hit()


        # event menang: boss sudah muncul dan sudah tidak ada lagi di grup
        if boss_spawned and len(bosses) == 0:
            finish = True
            window.blit(win, (100, 200))


        # event kalah: ship menabrak musuh/boss, atau terlalu banyak yang lewat
        if sprite.spritecollide(ship, monsters, False) or sprite.spritecollide(ship, bosses, False) or lost >= max_lost:
            finish = True
            window.blit(lose, (200, 200))


        # kondisi reloading
        if reload == True:
            now_timer = timer()
            if now_timer - last_timer < 3:
                print('RELOADING')
                reload_teks = font2.render('Sedang reload cuy...', 1, (255, 0, 0))
                window.blit(reload_teks, (260, 460))

            else:
                print('SELESAI RELOADING')
                num_fire = 0
                reload = False

        display.update()


    for e in event.get():
        if e.type == QUIT:
            run = False


        if e.type == KEYDOWN:
            if e.key == K_SPACE:
                # fire_sound.play()
                # ship.fire()

                # kondisi tidak reload
                if num_fire < 5 and reload == False:
                    print('event tidak reload ke-', num_fire )
                    num_fire += 1
                    fire_sound.play()
                    ship.fire()

                # kondisi ketika reload/cooldown
                if num_fire >= 5 and reload == False:
                    print('event reload')
                    last_timer = timer()
                    reload = True

    clock.tick(FPS)

