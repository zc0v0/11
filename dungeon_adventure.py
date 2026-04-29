import random
from typing import List, Dict, Optional, Tuple, Callable
from abc import ABC, abstractmethod

class Skill:
    def __init__(self, name: str, mana_cost: int, damage: int, description: str):
        self.name = name
        self.mana_cost = mana_cost
        self.damage = damage
        self.description = description

class Item(ABC):
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    @abstractmethod
    def use(self, target: 'Character') -> bool:
        pass

class Consumable(Item):
    def __init__(self, name: str, description: str, effect: Callable[['Character'], bool]):
        super().__init__(name, description)
        self.effect = effect
    
    def use(self, target: 'Character') -> bool:
        return self.effect(target)

class Equipment(Item, ABC):
    def __init__(self, name: str, description: str, attack_bonus: int = 0, defense_bonus: int = 0):
        super().__init__(name, description)
        self.attack_bonus = attack_bonus
        self.defense_bonus = defense_bonus
    
    @abstractmethod
    def equip(self, target: 'Character') -> bool:
        pass
    
    def use(self, target: 'Character') -> bool:
        return self.equip(target)

class Weapon(Equipment):
    def __init__(self, name: str, description: str, attack_bonus: int, attack_min: int, attack_max: int):
        super().__init__(name, description, attack_bonus=attack_bonus)
        self.attack_min = attack_min
        self.attack_max = attack_max
    
    def equip(self, target: 'Character') -> bool:
        if target.weapon:
            target.inventory.add_item(target.weapon)
        target.weapon = self
        print(f"你装备了 {self.name}！")
        print(f"攻击力加成: +{self.attack_bonus}")
        print(f"攻击范围: {self.attack_min}-{self.attack_max}")
        return True

class Armor(Equipment):
    def __init__(self, name: str, description: str, defense_bonus: int, max_hp_bonus: int = 0):
        super().__init__(name, description, defense_bonus=defense_bonus)
        self.max_hp_bonus = max_hp_bonus
    
    def equip(self, target: 'Character') -> bool:
        if target.armor:
            target.inventory.add_item(target.armor)
        target.armor = self
        target.max_hp += self.max_hp_bonus
        print(f"你装备了 {self.name}！")
        print(f"防御力加成: +{self.defense_bonus}")
        if self.max_hp_bonus > 0:
            print(f"最大生命值加成: +{self.max_hp_bonus}")
        return True

class Inventory:
    def __init__(self, capacity: int = 20):
        self.items: List[Item] = []
        self.capacity = capacity
    
    def add_item(self, item: Item) -> bool:
        if len(self.items) >= self.capacity:
            print("背包已满！")
            return False
        self.items.append(item)
        return True
    
    def remove_item(self, index: int) -> Optional[Item]:
        if 0 <= index < len(self.items):
            return self.items.pop(index)
        return None
    
    def show_inventory(self) -> None:
        if not self.items:
            print("背包是空的。")
            return
        
        print("=" * 50)
        print("背包内容：")
        print("=" * 50)
        for i, item in enumerate(self.items):
            item_type = "消耗品" if isinstance(item, Consumable) else "装备"
            print(f"[{i+1}] {item.name} ({item_type})")
            print(f"    {item.description}")
        print("=" * 50)

class Character(ABC):
    def __init__(self, name: str, max_hp: int, max_mp: int, base_attack_min: int, base_attack_max: int, base_defense: int, crit_chance: float = 0.1, dodge_chance: float = 0.05):
        self.name = name
        self.max_hp = max_hp
        self.hp = max_hp
        self.max_mp = max_mp
        self.mp = max_mp
        self.base_attack_min = base_attack_min
        self.base_attack_max = base_attack_max
        self.base_defense = base_defense
        self.crit_chance = crit_chance
        self.dodge_chance = dodge_chance
        self.level = 1
        self.exp = 0
        self.exp_to_next_level = 100
        self.skills: List[Skill] = []
        self.inventory = Inventory()
        self.weapon: Optional[Weapon] = None
        self.armor: Optional[Armor] = None
    
    def get_total_attack_min(self) -> int:
        if self.weapon:
            return self.base_attack_min + self.weapon.attack_bonus + self.weapon.attack_min
        return self.base_attack_min
    
    def get_total_attack_max(self) -> int:
        if self.weapon:
            return self.base_attack_max + self.weapon.attack_bonus + self.weapon.attack_max
        return self.base_attack_max
    
    def get_total_defense(self) -> int:
        if self.armor:
            return self.base_defense + self.armor.defense_bonus
        return self.base_defense
    
    def take_damage(self, damage: int) -> Tuple[int, bool]:
        if random.random() < self.dodge_chance:
            print(f"{self.name} 闪避了攻击！")
            return (0, True)
        
        actual_damage = max(1, damage - self.get_total_defense())
        self.hp -= actual_damage
        print(f"{self.name} 受到了 {actual_damage} 点伤害！")
        return (actual_damage, False)
    
    def attack_target(self, target: 'Character') -> Tuple[int, bool]:
        damage = random.randint(self.get_total_attack_min(), self.get_total_attack_max())
        is_crit = random.random() < self.crit_chance
        
        if is_crit:
            damage = int(damage * 1.5)
            print(f"暴击！{self.name} 发动了暴击攻击！")
        
        print(f"{self.name} 对 {target.name} 发动攻击！")
        actual_damage, dodged = target.take_damage(damage)
        
        if not dodged and is_crit:
            print(f"暴击造成了 {actual_damage} 点伤害！")
        
        return (actual_damage, is_crit)
    
    def use_skill(self, skill: Skill, target: 'Character') -> bool:
        if self.mp < skill.mana_cost:
            print("魔法值不足！")
            return False
        
        self.mp -= skill.mana_cost
        print(f"{self.name} 使用了 {skill.name}！")
        print(f"消耗 {skill.mana_cost} 点魔法值")
        
        is_crit = random.random() < self.crit_chance
        damage = skill.damage
        
        if is_crit:
            damage = int(damage * 1.5)
            print(f"暴击！技能伤害翻倍！")
        
        actual_damage, _ = target.take_damage(damage)
        return True
    
    def gain_exp(self, amount: int) -> bool:
        self.exp += amount
        print(f"获得 {amount} 点经验值！")
        
        leveled_up = False
        while self.exp >= self.exp_to_next_level:
            self.exp -= self.exp_to_next_level
            self.level += 1
            self.level_up()
            leveled_up = True
        
        return leveled_up
    
    @abstractmethod
    def level_up(self) -> None:
        pass

class Warrior(Character):
    def __init__(self):
        super().__init__(
            name="战士",
            max_hp=150,
            max_mp=30,
            base_attack_min=12,
            base_attack_max=18,
            base_defense=8,
            crit_chance=0.1,
            dodge_chance=0.05
        )
        self.skills = [
            Skill("猛击", mana_cost=10, damage=30, description="强力的物理攻击"),
            Skill("战吼", mana_cost=15, damage=40, description="使用全力攻击敌人")
        ]
    
    def level_up(self) -> None:
        print(f"\n{'=' * 50}")
        print(f"恭喜！等级提升到 {self.level} 级！")
        print(f"{'=' * 50}")
        
        hp_gain = 20
        mp_gain = 5
        attack_gain_min = 2
        attack_gain_max = 2
        defense_gain = 2
        
        self.max_hp += hp_gain
        self.hp = self.max_hp
        self.max_mp += mp_gain
        self.mp = self.max_mp
        self.base_attack_min += attack_gain_min
        self.base_attack_max += attack_gain_max
        self.base_defense += defense_gain
        self.crit_chance += 0.02
        
        print(f"生命值: +{hp_gain} (当前: {self.max_hp})")
        print(f"魔法值: +{mp_gain} (当前: {self.max_mp})")
        print(f"攻击力: +{attack_gain_min}-{attack_gain_max}")
        print(f"防御力: +{defense_gain}")
        print(f"暴击率: +2%")
        print(f"{'=' * 50}\n")
        
        self.exp_to_next_level = int(self.exp_to_next_level * 1.5)

class Assassin(Character):
    def __init__(self):
        super().__init__(
            name="刺客",
            max_hp=100,
            max_mp=50,
            base_attack_min=15,
            base_attack_max=25,
            base_defense=4,
            crit_chance=0.25,
            dodge_chance=0.2
        )
        self.skills = [
            Skill("背刺", mana_cost=15, damage=45, description="从背后发动的致命一击"),
            Skill("毒刃", mana_cost=20, damage=35, description="淬毒的匕首攻击")
        ]
    
    def level_up(self) -> None:
        print(f"\n{'=' * 50}")
        print(f"恭喜！等级提升到 {self.level} 级！")
        print(f"{'=' * 50}")
        
        hp_gain = 12
        mp_gain = 8
        attack_gain_min = 3
        attack_gain_max = 4
        defense_gain = 1
        
        self.max_hp += hp_gain
        self.hp = self.max_hp
        self.max_mp += mp_gain
        self.mp = self.max_mp
        self.base_attack_min += attack_gain_min
        self.base_attack_max += attack_gain_max
        self.base_defense += defense_gain
        self.crit_chance += 0.03
        self.dodge_chance += 0.02
        
        print(f"生命值: +{hp_gain} (当前: {self.max_hp})")
        print(f"魔法值: +{mp_gain} (当前: {self.max_mp})")
        print(f"攻击力: +{attack_gain_min}-{attack_gain_max}")
        print(f"防御力: +{defense_gain}")
        print(f"暴击率: +3%")
        print(f"闪避率: +2%")
        print(f"{'=' * 50}\n")
        
        self.exp_to_next_level = int(self.exp_to_next_level * 1.5)

class Mage(Character):
    def __init__(self):
        super().__init__(
            name="法师",
            max_hp=80,
            max_mp=100,
            base_attack_min=8,
            base_attack_max=12,
            base_defense=3,
            crit_chance=0.15,
            dodge_chance=0.08
        )
        self.skills = [
            Skill("火球术", mana_cost=20, damage=50, description="召唤火焰攻击敌人"),
            Skill("冰冻术", mana_cost=25, damage=60, description="寒冰之力造成伤害"),
            Skill("闪电链", mana_cost=30, damage=80, description="强力的雷电攻击")
        ]
    
    def level_up(self) -> None:
        print(f"\n{'=' * 50}")
        print(f"恭喜！等级提升到 {self.level} 级！")
        print(f"{'=' * 50}")
        
        hp_gain = 10
        mp_gain = 15
        attack_gain_min = 1
        attack_gain_max = 2
        defense_gain = 1
        
        self.max_hp += hp_gain
        self.hp = self.max_hp
        self.max_mp += mp_gain
        self.mp = self.max_mp
        self.base_attack_min += attack_gain_min
        self.base_attack_max += attack_gain_max
        self.base_defense += defense_gain
        self.crit_chance += 0.02
        
        print(f"生命值: +{hp_gain} (当前: {self.max_hp})")
        print(f"魔法值: +{mp_gain} (当前: {self.max_mp})")
        print(f"攻击力: +{attack_gain_min}-{attack_gain_max}")
        print(f"防御力: +{defense_gain}")
        print(f"暴击率: +2%")
        print(f"{'=' * 50}\n")
        
        self.exp_to_next_level = int(self.exp_to_next_level * 1.5)

class Monster(Character):
    def __init__(self, name: str, max_hp: int, max_mp: int, attack_min: int, attack_max: int, defense: int, exp_reward: int, crit_chance: float = 0.05, dodge_chance: float = 0.05):
        super().__init__(name, max_hp, max_mp, attack_min, attack_max, defense, crit_chance, dodge_chance)
        self.exp_reward = exp_reward
    
    def level_up(self) -> None:
        pass

class Boss(Monster):
    def __init__(self, name: str, max_hp: int, max_mp: int, attack_min: int, attack_max: int, defense: int, exp_reward: int, aoe_damage: int):
        super().__init__(name, max_hp, max_mp, attack_min, attack_max, defense, exp_reward, crit_chance=0.1, dodge_chance=0.1)
        self.aoe_damage = aoe_damage
        self.aoe_cooldown = 0
    
    def use_aoe_attack(self, target: Character) -> bool:
        if self.aoe_cooldown > 0:
            return False
        
        print(f"\n{'!' * 50}")
        print(f"{self.name} 释放了全屏攻击！")
        print(f"{'!' * 50}\n")
        
        actual_damage, _ = target.take_damage(self.aoe_damage)
        self.aoe_cooldown = 3
        return True
    
    def attack_target(self, target: Character) -> Tuple[int, bool]:
        if self.aoe_cooldown == 0 and random.random() < 0.3:
            self.use_aoe_attack(target)
            return (self.aoe_damage, False)
        
        if self.aoe_cooldown > 0:
            self.aoe_cooldown -= 1
        
        return super().attack_target(target)

class Dungeon:
    def __init__(self, player: Character):
        self.player = player
        self.current_floor = 1
        self.total_floors = 10
        self.game_over = False
        self.victory = False
    
    def create_monster(self, floor: int) -> Monster:
        monsters_data = [
            {"name": "哥布林", "hp": 30, "mp": 0, "atk_min": 5, "atk_max": 10, "def": 2, "exp": 30},
            {"name": "骷髅", "hp": 40, "mp": 0, "atk_min": 8, "atk_max": 12, "def": 3, "exp": 40},
            {"name": "史莱姆", "hp": 25, "mp": 0, "atk_min": 4, "atk_max": 8, "def": 1, "exp": 25},
            {"name": "狼人", "hp": 50, "mp": 0, "atk_min": 10, "atk_max": 15, "def": 4, "exp": 50},
            {"name": "蝙蝠群", "hp": 35, "mp": 0, "atk_min": 6, "atk_max": 11, "def": 2, "exp": 35},
            {"name": "幽灵", "hp": 45, "mp": 20, "atk_min": 9, "atk_max": 14, "def": 3, "exp": 45}
        ]
        
        floor_multiplier = 1 + (floor - 1) * 0.2
        monster_data = random.choice(monsters_data)
        
        return Monster(
            name=monster_data["name"],
            max_hp=int(monster_data["hp"] * floor_multiplier),
            max_mp=int(monster_data["mp"] * floor_multiplier),
            attack_min=int(monster_data["atk_min"] * floor_multiplier),
            attack_max=int(monster_data["atk_max"] * floor_multiplier),
            defense=int(monster_data["def"] * floor_multiplier),
            exp_reward=int(monster_data["exp"] * floor_multiplier),
            crit_chance=0.05 + floor * 0.01,
            dodge_chance=0.05 + floor * 0.005
        )
    
    def create_boss(self) -> Boss:
        return Boss(
            name="暗黑龙王",
            max_hp=500,
            max_mp=100,
            attack_min=25,
            attack_max=40,
            defense=15,
            exp_reward=500,
            aoe_damage=50
        )
    
    def create_random_item(self) -> Item:
        item_types = ["consumable", "weapon", "armor"]
        item_type = random.choice(item_types)
        
        if item_type == "consumable":
            consumables = [
                ("小型生命药水", "恢复30点生命值", lambda p: self.heal_player(p, 30)),
                ("中型生命药水", "恢复60点生命值", lambda p: self.heal_player(p, 60)),
                ("大型生命药水", "恢复100点生命值", lambda p: self.heal_player(p, 100)),
                ("魔法药水", "恢复50点魔法值", lambda p: self.restore_mp(p, 50)),
                ("全效药水", "恢复全部生命值和魔法值", lambda p: self.full_restore(p))
            ]
            name, desc, effect = random.choice(consumables)
            return Consumable(name, desc, effect)
        
        elif item_type == "weapon":
            weapons = [
                ("铁剑", "普通的铁剑", 2, 8, 12),
                ("钢剑", "精良的钢剑", 4, 10, 15),
                ("暗影匕首", "刺客专用匕首", 6, 12, 20),
                ("魔法法杖", "蕴含魔力的法杖", 3, 6, 10),
                ("烈焰之剑", "附魔火焰的利剑", 8, 15, 22)
            ]
            name, desc, atk_bonus, atk_min, atk_max = random.choice(weapons)
            return Weapon(name, desc, atk_bonus, atk_min, atk_max)
        
        else:
            armors = [
                ("皮甲", "轻便的皮甲", 3, 10),
                ("锁子甲", "坚固的锁子甲", 6, 20),
                ("板甲", "重型板甲", 10, 30),
                ("魔法长袍", "法师专用长袍", 4, 15),
                ("暗影斗篷", "刺客专用斗篷", 5, 12)
            ]
            name, desc, def_bonus, hp_bonus = random.choice(armors)
            return Armor(name, desc, def_bonus, hp_bonus)
    
    def heal_player(self, player: Character, amount: int) -> bool:
        heal_amount = min(amount, player.max_hp - player.hp)
        player.hp += heal_amount
        print(f"恢复了 {heal_amount} 点生命值！")
        return True
    
    def restore_mp(self, player: Character, amount: int) -> bool:
        restore_amount = min(amount, player.max_mp - player.mp)
        player.mp += restore_amount
        print(f"恢复了 {restore_amount} 点魔法值！")
        return True
    
    def full_restore(self, player: Character) -> bool:
        player.hp = player.max_hp
        player.mp = player.max_mp
        print("生命值和魔法值已完全恢复！")
        return True
    
    def show_player_status(self) -> None:
        print(f"\n{'=' * 50}")
        print(f"{self.player.name} 状态")
        print(f"{'=' * 50}")
        print(f"等级: {self.player.level}")
        print(f"经验值: {self.player.exp}/{self.player.exp_to_next_level}")
        print(f"生命值: {self.player.hp}/{self.player.max_hp}")
        print(f"魔法值: {self.player.mp}/{self.player.max_mp}")
        print(f"攻击力: {self.player.get_total_attack_min()}-{self.player.get_total_attack_max()}")
        print(f"防御力: {self.player.get_total_defense()}")
        print(f"暴击率: {int(self.player.crit_chance * 100)}%")
        print(f"闪避率: {int(self.player.dodge_chance * 100)}%")
        
        if self.player.weapon:
            print(f"\n装备武器: {self.player.weapon.name}")
        if self.player.armor:
            print(f"装备防具: {self.player.armor.name}")
        
        print(f"{'=' * 50}\n")
    
    def show_monster_status(self, monster: Monster) -> None:
        print(f"\n{monster.name} 状态:")
        print(f"生命值: {monster.hp}/{monster.max_hp}")
        print(f"攻击力: {monster.get_total_attack_min()}-{monster.get_total_attack_max()}")
        print(f"防御力: {monster.get_total_defense()}")
    
    def combat(self, monster: Monster) -> bool:
        print(f"\n{'*' * 50}")
        print(f"战斗开始！你遇到了 {monster.name}！")
        print(f"{'*' * 50}\n")
        
        while self.player.hp > 0 and monster.hp > 0:
            self.show_monster_status(monster)
            self.show_player_status()
            
            print("请选择行动：")
            print("1. 普通攻击")
            print("2. 使用技能")
            print("3. 使用物品")
            print("4. 尝试逃跑")
            
            choice = input("请输入选项 (1-4): ")
            
            if choice == "1":
                self.player.attack_target(monster)
            
            elif choice == "2":
                if not self.player.skills:
                    print("你没有可用的技能！")
                    continue
                
                print("\n可用技能：")
                for i, skill in enumerate(self.player.skills):
                    print(f"[{i+1}] {skill.name} (消耗 {skill.mana_cost} MP, 伤害: {skill.damage})")
                    print(f"    {skill.description}")
                
                skill_choice = input("请选择技能 (输入数字或 'q' 返回): ")
                if skill_choice.lower() == 'q':
                    continue
                
                try:
                    skill_index = int(skill_choice) - 1
                    if 0 <= skill_index < len(self.player.skills):
                        self.player.use_skill(self.player.skills[skill_index], monster)
                    else:
                        print("无效的选择！")
                        continue
                except ValueError:
                    print("请输入有效的数字！")
                    continue
            
            elif choice == "3":
                self.player.inventory.show_inventory()
                if not self.player.inventory.items:
                    continue
                
                item_choice = input("请选择要使用的物品 (输入数字或 'q' 返回): ")
                if item_choice.lower() == 'q':
                    continue
                
                try:
                    item_index = int(item_choice) - 1
                    if 0 <= item_index < len(self.player.inventory.items):
                        item = self.player.inventory.items[item_index]
                        if item.use(self.player):
                            if isinstance(item, Consumable):
                                self.player.inventory.remove_item(item_index)
                    else:
                        print("无效的选择！")
                        continue
                except ValueError:
                    print("请输入有效的数字！")
                    continue
            
            elif choice == "4":
                if random.random() < 0.5:
                    print("\n逃跑失败！怪物趁机攻击了你！")
                    self.player.hp -= 5
                    print("你损失了 5 点生命值。")
                else:
                    print("\n你成功逃跑了！")
                    return False
            
            else:
                print("无效的选择，请输入 1-4。")
                continue
            
            if monster.hp <= 0:
                print(f"\n{'=' * 50}")
                print(f"你击败了 {monster.name}！")
                print(f"{'=' * 50}\n")
                
                self.player.gain_exp(monster.exp_reward)
                
                if random.random() < 0.5:
                    dropped_item = self.create_random_item()
                    print(f"{monster.name} 掉落了 {dropped_item.name}！")
                    if self.player.inventory.add_item(dropped_item):
                        print("物品已放入背包。")
                
                return True
            
            print(f"\n{monster.name} 的回合...")
            monster.attack_target(self.player)
            
            if self.player.hp <= 0:
                print(f"\n{'=' * 50}")
                print("游戏结束 (Game Over)")
                print(f"你被 {monster.name} 击败了...")
                print(f"{'=' * 50}\n")
                self.game_over = True
                return False
        
        return False
    
    def explore_floor(self) -> None:
        print(f"\n{'#' * 50}")
        print(f"第 {self.current_floor} 层")
        print(f"{'#' * 50}")
        
        self.show_player_status()
        
        if self.current_floor == self.total_floors:
            print("\n这是地牢的最后一层！")
            print("暗黑龙王正在等待着你...\n")
            boss = self.create_boss()
            if self.combat(boss):
                self.victory = True
                print(f"\n{'=' * 50}")
                print("恭喜！你成功击败了暗黑龙王！")
                print("你是真正的勇士！地牢已被征服！")
                print(f"{'=' * 50}\n")
            return
        
        event = random.choice(["monster", "treasure", "rest"])
        
        if event == "monster":
            monster = self.create_monster(self.current_floor)
            if self.combat(monster):
                self.current_floor += 1
        
        elif event == "treasure":
            print("\n你发现了一个宝箱！")
            item = self.create_random_item()
            print(f"宝箱里有: {item.name}")
            print(f"描述: {item.description}")
            
            choice = input("是否要拾取这个物品？(y/n): ")
            if choice.lower() == 'y':
                if self.player.inventory.add_item(item):
                    print("物品已放入背包。")
                else:
                    print("背包已满，无法拾取。")
            else:
                print("你放弃了这个物品。")
            
            self.current_floor += 1
        
        else:
            print("\n你发现了一个安全的休息点。")
            print("你可以在这里恢复体力。")
            
            hp_restore = int(self.player.max_hp * 0.3)
            mp_restore = int(self.player.max_mp * 0.3)
            
            self.player.hp = min(self.player.max_hp, self.player.hp + hp_restore)
            self.player.mp = min(self.player.max_mp, self.player.mp + mp_restore)
            
            print(f"你恢复了 {hp_restore} 点生命值和 {mp_restore} 点魔法值。")
            self.current_floor += 1
    
    def play(self) -> None:
        print(f"\n{'=' * 60}")
        print("欢迎来到文字地牢冒险！")
        print(f"{'=' * 60}")
        print("\n游戏规则：")
        print("1. 你需要通过10层地牢")
        print("2. 每层可能遇到怪物、宝箱或休息点")
        print("3. 第10层是Boss战，击败Boss即可通关")
        print("4. 战斗中可以使用普通攻击、技能或物品")
        print("5. 击败怪物可获得经验值，升级提升属性")
        print(f"{'=' * 60}\n")
        
        while not self.game_over and not self.victory and self.current_floor <= self.total_floors:
            self.explore_floor()

def select_class() -> Character:
    print("请选择你的职业：")
    print("\n1. 战士")
    print("   高生命值、高防御力、中等攻击力")
    print("   技能：猛击、战吼")
    print("   特点：生存能力强，适合新手")
    
    print("\n2. 刺客")
    print("   中等生命值、低防御力、高攻击力")
    print("   技能：背刺、毒刃")
    print("   特点：高暴击率、高闪避率，输出强力但脆弱")
    
    print("\n3. 法师")
    print("   低生命值、低防御力、低物理攻击")
    print("   技能：火球术、冰冻术、闪电链")
    print("   特点：高魔法值、强力魔法技能，依赖技能输出")
    
    while True:
        choice = input("\n请选择职业 (1-3): ")
        if choice == "1":
            return Warrior()
        elif choice == "2":
            return Assassin()
        elif choice == "3":
            return Mage()
        else:
            print("无效的选择，请输入 1、2 或 3。")

def main():
    player = select_class()
    
    print(f"\n你选择了 {player.name}！")
    
    starter_weapon = Weapon("木剑", "新手用的木剑", 0, 5, 8)
    player.inventory.add_item(starter_weapon)
    
    potion1 = Consumable("小型生命药水", "恢复30点生命值", lambda p: Dungeon(player).heal_player(p, 30))
    potion2 = Consumable("小型生命药水", "恢复30点生命值", lambda p: Dungeon(player).heal_player(p, 30))
    player.inventory.add_item(potion1)
    player.inventory.add_item(potion2)
    
    print("\n初始装备已放入背包。")
    print("你可以在战斗中使用 '使用物品' 选项来装备武器或使用消耗品。")
    
    dungeon = Dungeon(player)
    dungeon.play()

if __name__ == "__main__":
    main()
