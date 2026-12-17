import random

from data import all_class
from data import seed_position
from data import first_match_num_list



def class_random(class_list, ex_class_list, num):
    class_list      = class_list[:]
    ex_class_list   = ex_class_list[:]
    result =[]
    seed_positions = seed_position[num]     #シード位置を抽出
    total = len(class_list) + len(ex_class_list)        #処置回数用の値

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
    result = []
    first_match_list = first_match_num_list[num]       #試合数に対応したfirst_matchの2次元目の配列を取得
    result = [[] for _ in range(len(first_match_list))]          #resultに1次元目の配列を確保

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

def search_five(first_match_list):
    for i in range(len(first_match_list)):
        search_a    = False
        if len(first_match_list[i]) >= 2:
            search_a    = first_match_list[i][0] // 10 == 5 and first_match_list[i][1] // 10 == 5
        search_b    =False
        if len(first_match_list[i]) >= 4:
            search_b    = first_match_list[i][2] // 10 == 5 and first_match_list[i][3] // 10 == 5
        if search_a or search_b: 
            return False
    return True


def main_control(main_calss, ex_class):
    participate_class   = main_calss      #出場クラスのリスト
    num_of_class        = len(participate_class)      #出場クラス数   
    excellent_class     = ex_class     #上位クラスのリスト(一位から三位)
    normal_class         = [c for c in participate_class if c not in excellent_class]        #上位クラスではない参加クラスのリスト   list comprehensionを使用
        
    count = 0
    while True:
        random_class_list   = class_random(normal_class, excellent_class, num_of_class)     #並び替えた後のリスト
        first_match          = input_first_match(random_class_list, num_of_class)      #初戦の試合番号を振り分け
        
        if search_five(first_match):
            break
        count += 1
        if count % 1000 == 0:
            print("retry:", count)
            for m in first_match:
                print(m)
    return random_class_list, num_of_class

def main_control_first(main_class, ex_class):
    participate_class   = main_class      #出場クラスのリスト
    num_of_class        = len(participate_class)      #出場クラス数   
    excellent_class     = ex_class     #上位クラスのリスト(一位から三位)
    normal_class         = [c for c in participate_class if c not in excellent_class]        #上位クラスではない参加クラスのリスト   list comprehensionを使用
    

    count = 0
    while True:
        random_class_list   = class_random(normal_class, excellent_class, num_of_class)     #並び替えた後のリスト
        first_match          = input_first_match(random_class_list, num_of_class)      #初戦の試合番号を振り分け
                
        if search_five(first_match):
            break
        count += 1
        if count % 1000 == 0:
            print("retry:", count)
            for m in first_match:
                print(m)
    return random_class_list, first_match, num_of_class

def main_control_first_2(first_match_list, main_class, ex_class):
    first_match_list = [match[:] for match in first_match_list]

    participate_class   = main_class     #出場クラスのリスト
    num_of_class        = len(participate_class)      #出場クラス数   
    excellent_class     = ex_class      #上位クラスのリスト(一位から三位)
    normal_class         = [c for c in participate_class if c not in excellent_class]        #上位クラスではない参加クラスのリスト   list comprehensionを使用

    count                   = 0
    best_random_class_list  = None
    best_merged             = None
    min_overlap             = float("inf")

    while count < 5000:
        random_class_list   = class_random(normal_class, excellent_class, num_of_class)     #並び替えた後のリスト
        now_first_match     = input_first_match(random_class_list, num_of_class)      #初戦の試合番号を振り分け

        if  not search_five(now_first_match):
            count   += 1
            continue

        previous_matches    = [match[:] for match in first_match_list]
        current_matches     = [match[:] for match in now_first_match]

        max_length  = max(len(previous_matches), len(current_matches))

        while len(previous_matches)    < max_length:
            previous_matches.append([])
        while len(current_matches)      < max_length:
            current_matches.append([])
        
        merged          = []
        overlap_count   = 0


        for previous, current in zip(previous_matches, current_matches):
            merged_match    = previous + current

            overlap_count   += len(merged_match)-len(set(merged_match))
            merged.append(merged_match)

        if overlap_count == 0:
            return random_class_list, merged, num_of_class, 0

        if overlap_count < min_overlap:
            min_overlap             = overlap_count
            best_random_class_list  = random_class_list
            best_merged             = merged

        count += 1

        if best_random_class_list is None:
            return None, None, num_of_class, float("inf")
    
        return best_random_class_list, best_merged, num_of_class, min_overlap
