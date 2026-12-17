import random

from data import all_class
from data import seed_position
from data import first_match_num_list


def class_random(class_list, ex_class_list, num):
    class_list = class_list[:]
    ex_class_list = ex_class_list[:]
    result = []
    seed_positions = seed_position[num]  # シード位置を抽出
    total = len(class_list) + len(ex_class_list)

    for i in range(total):
        if i in seed_positions:
            if ex_class_list:
                choice_class = random.choice(ex_class_list)
                ex_class_list.remove(choice_class)
            else:
                choice_class = random.choice(class_list)
                class_list.remove(choice_class)
        else:
            if class_list:
                choice_class = random.choice(class_list)
                class_list.remove(choice_class)
            else:
                choice_class = random.choice(ex_class_list)
                ex_class_list.remove(choice_class)

        result.append(choice_class)

    return result


def input_first_match(class_list, num):
    first_match_list = first_match_num_list[num]
    result = [[] for _ in range(len(first_match_list))]

    for i in range(len(first_match_list)):
        for c in first_match_list[i]:
            result[i].append(class_list[c])

    return result


def translate_list(class_list):
    result = []

    for address in class_list:
        class_address_i = address // 10 - 1
        class_address_j = address % 10 - 1
        result.append(all_class[class_address_i][class_address_j])

    return result


def count_five_conflicts(first_match_list):
    """初戦における5年生同士の対戦数を数える。"""
    conflicts = 0
    for match in first_match_list:
        if len(match) >= 2 and match[0] // 10 == 5 and match[1] // 10 == 5:
            conflicts += 1
        if len(match) >= 4 and match[2] // 10 == 5 and match[3] // 10 == 5:
            conflicts += 1
    return conflicts


def search_five(first_match_list):
    """5年生同士が初戦で当たらない場合はTrueを返す。"""
    return count_five_conflicts(first_match_list) == 0


def main_control(main_class, ex_class, max_attempts=50000):
    """5年生ルールのみを適用して組み合わせを作成する。"""
    participate_class = main_class
    num_of_class = len(participate_class)
    excellent_class = [c for c in ex_class if c in participate_class]
    normal_class = [c for c in participate_class if c not in excellent_class]

    best_random_class_list = None
    best_first_match = None
    min_five_conflicts = float("inf")

    for _ in range(max_attempts):
        random_class_list = class_random(normal_class, excellent_class, num_of_class)
        first_match = input_first_match(random_class_list, num_of_class)

        five_conflicts = count_five_conflicts(first_match)
        if five_conflicts == 0:
            return random_class_list, first_match, num_of_class

        if five_conflicts < min_five_conflicts:
            min_five_conflicts = five_conflicts
            best_random_class_list = random_class_list
            best_first_match = first_match

    return best_random_class_list, best_first_match, num_of_class


def main_control_2(first_match_list, main_class, ex_class, max_attempts=50000):
    """5年生ルールと他種目との初戦重複回避ルールを適用して組み合わせを作成する。

    完全な重複なし解が見つからない場合は、5年生ルールを満たした上で
    初戦重複数の最小となる最適な組み合わせと重複数を返す。
    """
    prev_sets = [set(match) for match in first_match_list]

    participate_class = main_class
    num_of_class = len(participate_class)
    excellent_class = [c for c in ex_class if c in participate_class]
    normal_class = [c for c in participate_class if c not in excellent_class]

    best_random_class_list = None
    best_now_first_match = None
    min_conflicts = float("inf")

    fallback_random_class_list = None
    fallback_now_first_match = None
    min_fallback_score = (float("inf"), float("inf"))

    for _ in range(max_attempts):
        random_class_list = class_random(normal_class, excellent_class, num_of_class)
        now_first_match = input_first_match(random_class_list, num_of_class)

        conflict_count = 0
        for prev_set, current in zip(prev_sets, now_first_match):
            if prev_set:
                conflict_count += len(prev_set.intersection(current))

        five_conflicts = count_five_conflicts(now_first_match)

        if five_conflicts == 0:
            if conflict_count == 0:
                return random_class_list, now_first_match, num_of_class, 0
            if conflict_count < min_conflicts:
                min_conflicts = conflict_count
                best_random_class_list = random_class_list
                best_now_first_match = now_first_match
        else:
            score = (five_conflicts, conflict_count)
            if score < min_fallback_score:
                min_fallback_score = score
                fallback_random_class_list = random_class_list
                fallback_now_first_match = now_first_match

    if best_random_class_list is not None:
        return best_random_class_list, best_now_first_match, num_of_class, min_conflicts

    return (
        fallback_random_class_list,
        fallback_now_first_match,
        num_of_class,
        min_fallback_score[1],
    )
