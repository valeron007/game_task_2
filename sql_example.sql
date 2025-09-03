
-- select * from level;

-- select * from player;

-- select * from player_level;

-- select * from level_prize;

-- select * from prize;

-- select * from player_prize;

select player.id, player.name, level.title, pl.is_completed, prize.title
from player
JOIN player_level as pl ON player.id = pl.player_id
JOIN level ON pl.level_id = level.id
JOIN player_prize as lep ON lep.player_id = player.id
JOIN prize ON prize.id = lep.prize_id;

