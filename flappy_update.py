import pygame, sys, random, os

def draw_floor():
	for i in range(FLOOR_TILE_COUNT):
		screen.blit(floor_surface,(floor_x_pos + i * FLOOR_WIDTH, FLOOR_Y_POS))

def create_pipe():
	random_pipe_pos = random.choice(pipe_height)
	bottom_surface = build_pipe_surface()
	top_surface = build_pipe_surface()
	bottom_pipe = bottom_surface.get_rect(midtop = (700,random_pipe_pos))
	top_pipe = top_surface.get_rect(midbottom = (700,random_pipe_pos - PIPE_GAP))
	return {'surface': bottom_surface, 'rect': bottom_pipe}, {'surface': top_surface, 'rect': top_pipe}

def build_pipe_surface():
	pipe_surface = pygame.Surface((PIPE_WIDTH, PIPE_TEXTURE_HEIGHT), pygame.SRCALPHA)
	tile_size = max(1, int(PIPE_TILE_SIZE * PIPE_TILE_SCALE_MULTIPLIER))
	tile_w = min(PIPE_WIDTH, tile_size)
	tile_h = tile_size
	x = (PIPE_WIDTH - tile_w) // 2
	y = PIPE_END_MARGIN

	# One vertical row of touching images.
	while y < PIPE_TEXTURE_HEIGHT - PIPE_END_MARGIN:
		piece = random.choice(pipe_texture_pieces)
		scaled_piece = pygame.transform.smoothscale(piece, (tile_w, tile_h))
		pipe_surface.blit(scaled_piece, (x, y))
		y += tile_h
	return pipe_surface

def move_pipes(pipes):
	for pipe in pipes:
		pipe['rect'].centerx -= 5
	visible_pipes = [pipe for pipe in pipes if pipe['rect'].right > -50]
	return visible_pipes

def draw_pipes(pipes):
	for pipe in pipes:
		screen.blit(pipe['surface'], pipe['rect'])

def check_collision(pipes):
	global can_score
	for pipe in pipes:
		if bird_rect.colliderect(pipe['rect']):
			death_sound.play()
			can_score = True
			return False

	if bird_rect.top <= -100 or bird_rect.bottom >= FLOOR_Y_POS:
		can_score = True
		return False

	return True

def rotate_bird(bird):
	new_bird = pygame.transform.rotozoom(bird,-bird_movement * 3,1)
	return new_bird

def bird_animation():
	new_bird = bird_frames[bird_index]
	new_bird_rect = new_bird.get_rect(center = (100,bird_rect.centery))
	return new_bird,new_bird_rect

def score_display(game_state):
	if game_state == 'main_game':
		score_surface = game_font.render(str(int(score)),True,(255,255,255))
		score_rect = score_surface.get_rect(center = (288,100))
		screen.blit(score_surface,score_rect)
	if game_state == 'game_over':
		score_surface = game_font.render(f'Score: {int(score)}' ,True,(255,255,255))
		score_rect = score_surface.get_rect(center = (288,100))
		screen.blit(score_surface,score_rect)

		high_score_surface = game_font.render(f'High score: {int(high_score)}',True,(255,255,255))
		high_score_rect = high_score_surface.get_rect(center = (288,850))
		screen.blit(high_score_surface,high_score_rect)

def update_score(score, high_score):
	if score > high_score:
		high_score = score
	return high_score

def pipe_score_check():
	global score, can_score 
	
	if pipe_list:
		for pipe in pipe_list:
			if 95 < pipe['rect'].centerx < 105 and can_score:
				score += 1
				score_sound.play()
				can_score = False
			if pipe['rect'].centerx < 0:
				can_score = True

#pygame.mixer.pre_init(frequency = 44100, size = 16, channels = 2, buffer = 1024)
pygame.init()
screen = pygame.display.set_mode((576,1024))
clock = pygame.time.Clock()
game_font = pygame.font.Font('04B_19.ttf',40)

# Game Variables
gravity = 0.45
bird_movement = 0
game_active = True
score = 0
high_score = 0
can_score = True
bg_surface = pygame.image.load('assets/background-day.png').convert()
bg_surface = pygame.transform.scale2x(bg_surface)

floor_surface = pygame.image.load('assets/base.png').convert_alpha()
floor_surface = pygame.transform.scale2x(floor_surface)
floor_x_pos = 0
FLOOR_WIDTH = floor_surface.get_width()
FLOOR_Y_POS = 800

#get breyt Y position af golfinnu með því að breyta tölunni hér fyrir ofan

FLOOR_TILE_COUNT = (screen.get_width() // FLOOR_WIDTH) + 3

bird_downflap = pygame.transform.scale2x(pygame.image.load('assets/dog-downflap.png').convert_alpha())
bird_midflap = pygame.transform.scale2x(pygame.image.load('assets/dog-midflap.png').convert_alpha())
bird_upflap = pygame.transform.scale2x(pygame.image.load('assets/dog-upflap.png').convert_alpha())
bird_frames = [bird_downflap,bird_midflap,bird_upflap]
bird_index = 0
bird_surface = bird_frames[bird_index]
bird_rect = bird_surface.get_rect(center = (100,512))

BIRDFLAP = pygame.USEREVENT + 1
pygame.time.set_timer(BIRDFLAP,200)

# bird_surface = pygame.image.load('assets/dog-midflap.png').convert_alpha()
# bird_surface = pygame.transform.scale2x(bird_surface)
# bird_rect = bird_surface.get_rect(center = (100,512))

pipe_texture_path = os.path.join('assets', 'Skeljar')
pipe_texture_files = [
	filename for filename in os.listdir(pipe_texture_path)
	if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))
]
pipe_texture_pieces = [
	pygame.transform.scale2x(
		pygame.image.load(os.path.join(pipe_texture_path, filename)).convert_alpha()
	)
	for filename in pipe_texture_files
]

# Fallback to classic pipe image if texture folder is empty.
if not pipe_texture_pieces:
	fallback_pipe = pygame.transform.scale2x(pygame.image.load('assets/pipe-green.png').convert_alpha())
	pipe_texture_pieces = [fallback_pipe]

PIPE_WIDTH = 120
PIPE_TEXTURE_HEIGHT = screen.get_height()
PIPE_GAP = 230
PIPE_TILE_SIZE = 26
PIPE_TILE_SCALE_MULTIPLIER = 5
PIPE_END_MARGIN = 60
pipe_list = []
SPAWNPIPE = pygame.USEREVENT
pygame.time.set_timer(SPAWNPIPE,1200)
pipe_height = [400,600,800]

game_over_surface = pygame.transform.scale2x(pygame.image.load('assets/message.png').convert_alpha())
game_over_rect = game_over_surface.get_rect(center = (288,512))

flap_sound = pygame.mixer.Sound('sound/sfx_wing.wav')
death_sound = pygame.mixer.Sound('sound/sfx_hit.wav')
score_sound = pygame.mixer.Sound('sound/sfx_point.wav')
score_sound_countdown = 100
SCOREEVENT = pygame.USEREVENT + 2
pygame.time.set_timer(SCOREEVENT,100)

while True:
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			pygame.quit()
			sys.exit()
		if event.type == pygame.KEYDOWN:
			if event.key == pygame.K_SPACE and game_active:
				bird_movement = 0
				bird_movement -= 10
				flap_sound.play()
			if event.key == pygame.K_SPACE and game_active == False:
				game_active = True
				pipe_list.clear()
				bird_rect.center = (100,512)
				bird_movement = 0 
				score = 0

		if event.type == SPAWNPIPE:
			pipe_list.extend(create_pipe())

		if event.type == BIRDFLAP:
			if bird_index < 2:
				bird_index += 1
			else:
				bird_index = 0

			bird_surface,bird_rect = bird_animation()

	screen.blit(bg_surface,(0,0))

	if game_active:
		# Bird
		bird_movement += gravity
		rotated_bird = rotate_bird(bird_surface)
		bird_rect.centery += bird_movement
		screen.blit(rotated_bird,bird_rect)
		game_active = check_collision(pipe_list)

		# Pipes
		pipe_list = move_pipes(pipe_list)
		draw_pipes(pipe_list)
		
		# Score
		pipe_score_check()
		score_display('main_game')
	else:
		screen.blit(game_over_surface,game_over_rect)
		high_score = update_score(score,high_score)
		score_display('game_over')


	# Floor
	floor_x_pos -= 1
	draw_floor()
	if floor_x_pos <= -FLOOR_WIDTH:
		floor_x_pos = 0
	

	pygame.display.update()
	clock.tick(120)
