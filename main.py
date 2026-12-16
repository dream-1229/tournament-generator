from control   import   main_control
from control   import   main_control_first
from control   import   main_control_first_2
from control   import   translate_list
from excel     import   create_excel_file

def main_function(sports):

    if not sports:
        raise ValueError("登録されていません")

    tournament_results  = []
    first_match_list    = None

    for index, sport in enumerate(sports):
        sport_name  = sport["name"]
        class_main  = sport["class_list"]
        class_ex    = sport["class_ex_list"]
        use_first_rule  = sport.get("use_first_rule", True)

        if not use_first_rule:
            class_list,class_num = main_control(class_main, class_ex)
        else:
            if first_match_list is None:
                class_list, first_match_list, class_num = main_control_first(class_main, class_ex)
            else:
                class_list, first_match_list, class_num = main_control_first_2(first_match_list, class_main, class_ex)
                if class_list is None or first_match_list is None:
                    raise RuntimeError(f"{sport_name}の組み合わせを作成できませんでした。")

        tournament_results.append({
            "name":         sport_name,
            "class_list":   translate_list(class_list),
            "class_num":    class_num
        })

    create_excel_file(tournament_results)  

    return tournament_results
