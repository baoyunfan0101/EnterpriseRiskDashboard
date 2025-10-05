"""
Module Name: Backend - Database
Project Name: The model for Assessing Risks in Enterprise Digital Transformation
Author: Bao Yunfan
Institution: Tongji University
Illustration: This module is to provide database operating API for Web module.
    Administrator can execute this script to back up databases as yet and refresh these databases.
-----
constant quantity data: question.csv, score.csv
database: db_answer, db_inform, db_score
"""

import pandas as pd
import datetime
import os
import shutil
import argparse

"""
constant quantity: question (question.csv)
question_id
score_id
stem
A   -   (default: 'none')
B
C
D
E
weight
"""


# read question data (default: get all questions)
def read_question(question_id='all'):
    df = pd.read_csv('question.csv', header=0, encoding='gbk')
    if question_id == 'all':
        return df
    return df[df['question_id'] == question_id].values.tolist()[0]


# get question_id list
def get_question_list():
    df = read_question()
    return df['question_id'].values.tolist()


"""
constant quantity: inform
"""


# get inform_id list
def get_inform_list():
    inform_list = [
        'q_capital',
        'q_staff',
        'q_system',
        'q_business',
        'q_business_specific',
        'q_position',
        'q_company',
        'q_email',
        'q_phone'
    ]
    return inform_list


"""
constant quantity: score (score.csv)
score_id
score_name
stem
1
2
3
4
5
"""


# read score data
def read_score():
    df = pd.read_csv('score.csv', header=0, encoding='gbk')
    return df


# get score_id list
def get_score_list():
    df = read_score()
    return df['score_id'].values.tolist()


# get score_id list of radar
def get_score_list_radar():
    score_id_list_radar = [
        ['1-1'],
        ['1-2'],
        ['1-3'],
        ['1-4-1',
         '1-4-2',
         '1-4-3',
         '1-4-4'],
        ['2-1-1',
         '2-1-2',
         '2-1-3',
         '2-1-4'],
        ['2-2-1',
         '2-2-2',
         '2-2-3'],
        ['2-3-1',
         '2-3-2',
         '2-3-3'],
        ['3-1'],
        ['3-2-1',
         '3-2-2',
         '3-2-3'],
        ['3-3-1',
         '3-3-2',
         '3-3-3',
         '3-3-4',
         '3-3-5'],
        ['0-1']
    ]
    score_name_list_radar = [
        '战略与规划',
        '沟通与共识',
        '文化开放协同',
        '资源匹配战略',
        '过往能力',
        '学习成长力',
        '外部资源整合能力',
        'IT与战略融合能力',
        '数字科技能力',
        '数字化项目的管理能力',
        '成果期望'
    ]
    return score_id_list_radar, score_name_list_radar


# get score_id list of a section (section_id: '0', '1', '2', '3')
def get_score_list_section(section_id):
    score_list = get_score_list()
    score_list_section = []
    for score_id in score_list:
        if score_id[0] == section_id:
            score_list_section.append(score_id)
    return score_list_section


# get section name (default: get all sections)
def get_section_name(section_id='all'):
    section_name_list = {
        '1': '愿景与战略',
        '2': '动态能力',
        '3': 'IT基础能力'
    }
    if section_id == 'all':
        return section_name_list.values()
    return section_name_list[section_id]


# get color of a section (section_id: '1', '2', '3', default: get all sections)
# ([DataColor, Background[data == 1], .., Background[data == 5], tint[0], tint[1])
def get_color(section_id='all'):
    color = {
        '1': ["#AB8CF7", "#FFDDDD", "#FFBBBB", "#FF9999", "#FF7777", "#FF5555", "#FFCCCC", "#FFDDDD"],
        '2': ["#2541F0", "#E9FFFF", "#C7FFDD", "#A5FFBB", "#83FF99", "#61FA77", "#B2FAC8", "#CCFAE2"],
        '3': ["#E05F5A", "#DDDDFF", "#BBBBFF", "#9999FF", "#7777FF", "#5555FF", "#CCCCFF", "#DDDDFF"]
    }
    if section_id == 'all':
        return list(color.values())
    return color[section_id]


# get score map (answer of question and its corresponding score)
def get_score_map():
    score_map = {
        'A': 5,
        'B': 4,
        'C': 3,
        'D': 2,
        'E': 1
    }
    return score_map


"""
dataset db_answer
id      -   user_id
ip      -   ip
time    -   when set id
next_question - e.g. q1 ~ q31, inform, finish
q1      -   question_id (seen but not answered: 'seen', default: 'none')
..
q..     -   question_id (depends on get_question_list)
"""


# fundamental function of db_answer: load database
def load_db_answer():
    db_answer = pd.read_csv('db_answer.csv', header=0, encoding='gbk', dtype={'id': str})
    return db_answer


# fundamental function of db_answer: preserve database
def save_db_answer(db_answer, mode='w'):
    db_answer.to_csv('db_answer.csv', index=None, encoding='gbk', mode=mode)
    return


# record and return a new id
def set_new_id(ip):
    df = load_db_answer()
    new_id = str(len(df))

    question_list = get_question_list()

    # create a new row of db_answer
    new_row_map = {
        'id': new_id,
        'ip': ip,
        'time': str(datetime.datetime.now()),
        'next_question': question_list[0],
    }
    for question_id in question_list:
        new_row_map[question_id] = 'none'
    new_row = pd.Series(new_row_map)

    df = df.append(new_row, ignore_index=True)
    save_db_answer(df)
    return new_id


# judge if a id exist
def id_exist(user_id):
    df = load_db_answer()
    return user_id in df['id'].values.tolist()


# record answer of next_question
def set_answer(user_id, question_id, answer):
    df = load_db_answer()

    # question is seen but not answered
    if not answer:
        df.loc[df['id'] == user_id, question_id] = 'seen'
    else:
        df.loc[df['id'] == user_id, question_id] = answer

    save_db_answer(df)
    return


# get next question
def get_next_question(user_id):
    df = load_db_answer()
    return df.loc[df['id'] == user_id, 'next_question'].values[0]


# modify next question (next_question can be question_id, 'inform', 'finish', even 'next' or 'last')
def set_next_question(user_id, next_question='next'):
    df = load_db_answer()

    # next_question is a relative value ('next')
    if next_question == 'next':
        this_next_question = get_next_question(user_id)

        question_list = get_question_list()

        # create a map for next question
        next_map = {}
        for i in range(len(question_list)):
            # the last question
            if i + 1 == len(question_list):
                next_map[question_list[i]] = 'inform'
            else:
                next_map[question_list[i]] = question_list[i + 1]

        df.loc[df['id'] == user_id, 'next_question'] = next_map[this_next_question]

    # next_question is a relative value ('last')
    elif next_question == 'last':
        this_next_question = get_next_question(user_id)

        question_list = get_question_list()

        # create a map for last question
        last_map = {}
        for i in range(len(question_list)):
            # the first question
            if i == 0:
                last_map[question_list[i]] = question_list[i]
            else:
                last_map[question_list[i]] = question_list[i - 1]

        df.loc[df['id'] == user_id, 'next_question'] = last_map[this_next_question]

    # next_question is a exact value, including 'inform' or 'finish'
    else:
        df.loc[df['id'] == user_id, 'next_question'] = next_question

    save_db_answer(df)
    return


# get answer (default: get answers of all questions)
def get_answer(user_id, question_id='all'):
    df = load_db_answer()

    # recursion to get all answers
    if question_id == 'all':
        question_list = get_question_list()
        return [get_answer(user_id, i) for i in question_list]

    # get answer of an exact question
    return df.loc[df['id'] == user_id, question_id].values[0]


# check if all questions completed
def check_completed(user_id):
    question_list = get_question_list()
    for question_id in question_list:
        this_answer = get_answer(user_id, question_id)
        if this_answer == 'none' or this_answer == 'seen':
            return question_id
    return 'inform'


"""
dataset db_inform
id          -   user_id
q_capital   -   1. corporate capital
q_staff     -   2. company personnel size
q_system    -   3. company system (a exact string if q_system == 'E')
q_business  -   4. line of business (range: '1', '2', '3', '4', '5')
q_business_specific - 5. specific line of business (a exact string if q_business_specific == 'E')
q_position  -   6. position of respondent in company
q_company   -   6.1. name of company
q_email     -   6.2. email of respondent
q_phone     -   6.3. phone number of respondent (default: 'none')
"""


# fundamental function of db_inform: load database
def load_db_inform():
    db_inform = pd.read_csv('db_inform.csv', header=0, encoding='gbk', dtype={
        'id': str,
        'q_business': int,
        'q_phone': str
    })
    return db_inform


# fundamental function of db_inform: preserve database
def save_db_inform(db_inform, mode='w'):
    db_inform.to_csv('db_inform.csv', index=None, encoding='gbk', mode=mode)
    return


# record information form
def set_inform(user_id, inform_form):
    df = load_db_inform()

    # create a new row of db_inform
    df = df.append(pd.Series({'id': user_id}), ignore_index=True)

    for inform_id in get_inform_list():
        df.loc[df['id'] == user_id, inform_id] = inform_form[inform_id]

    save_db_inform(df)
    return


"""
dataset db_score
id  -   user_id
..  -   score of this score_id
"""


# fundamental function of db_score: load database
def load_db_score():
    db_score = pd.read_csv('db_score.csv', header=0, encoding='gbk', dtype={'id': str})
    return db_score


# fundamental function of db_score: preserve database
def save_db_score(db_score, mode='w'):
    db_score.to_csv('db_score.csv', index=None, encoding='gbk', mode=mode)
    return


# calculate score
def calculate_score(user_id):
    db_score = load_db_score()

    # its score already calculated
    if user_id in db_score['id'].values.tolist():
        return

    question = read_question()
    db_answer = load_db_answer()

    # create a new row of db_score
    new_row_map = {'id': user_id}
    for score_id in get_score_list():
        new_row_map[score_id] = 0
    new_row = pd.Series(new_row_map)

    db_score = db_score.append(new_row, ignore_index=True)

    for question_id in question['question_id'].values.tolist():
        t = db_answer.loc[db_answer['id'] == user_id, question_id].values

        # this question hasn't been answered
        if len(t) == 0 or t[0] == 'none' or t[0] == 'seen':
            continue

        this_score = t[0]
        score_id = question.loc[question['question_id'] == question_id, 'score_id'].values[0]
        weight = question.loc[question['question_id'] == question_id, 'weight'].values[0]
        score_map = get_score_map()
        db_score.loc[db_score['id'] == user_id, score_id] += score_map[this_score] * weight

    save_db_score(db_score)
    return


# get score data of score_id (default: get all scores)
def get_score(user_id, score_id='all'):
    df = load_db_score()
    if score_id == 'all':
        return df[df['id'] == user_id]
    return df.loc[df['id'] == user_id, score_id].values[0]


# get percentile
def get_percentile(user_id):
    db_inform = load_db_inform()
    db_score = load_db_score()
    percentile = {}

    for score_id in get_score_list():
        this_business = db_inform.loc[db_inform['id'] == user_id, 'q_business_specific'].values[0]

        this_list = db_score[
            db_score['id'].apply(
                lambda x: db_inform.loc[db_inform['id'] == x, 'q_business_specific'].values[0] == this_business
            )
        ][score_id].values.tolist()
        this_list.sort(reverse=True)

        this_score = db_score.loc[db_score['id'] == user_id, score_id].values[0]

        idx = len(this_list) - 1
        for i in range(0, len(this_list)):
            if this_list[i] <= this_score:
                idx = i
                break

        percentile[score_id] = 100 - round(100 * idx / len(this_list))

    return percentile


"""
admin operations
"""


# back up databases
def back_up_database(db_list):
    my_backups_dir = (
            os.path.dirname(__file__) +
            '/backups' +
            str(datetime.datetime.now()).replace(' ', '').replace('-', '').replace(':', '').replace('.', '')[0:14]
    )
    if not os.path.exists(my_backups_dir):
        os.makedirs(my_backups_dir)

    for db in db_list:
        exist_file = os.path.dirname(__file__) + '/' + db + '.csv'
        if os.path.isfile(exist_file):
            shutil.copy(exist_file, my_backups_dir + '/' + db + '.csv')
    return my_backups_dir


# refresh databases
def refresh_database(db_list, back_up=True):
    my_backups_dir = ''
    if back_up:
        my_backups_dir = back_up_database(db_list)

    if 'db_answer' in db_list:
        basic_columns = [
            'id',
            'ip',
            'time',
            'next_question'
        ]
        db_answer = pd.DataFrame(columns=basic_columns + get_question_list())
        save_db_answer(db_answer, 'w')

    if 'db_inform' in db_list:
        basic_columns = [
            'id'
        ]
        db_inform = pd.DataFrame(columns=basic_columns + get_inform_list())
        save_db_inform(db_inform, 'w')

    if 'db_score' in db_list:
        basic_columns = [
            'id'
        ]
        db_score = pd.DataFrame(columns=basic_columns + get_score_list())
        save_db_score(db_score, 'w')

    return my_backups_dir


# get admin list
def get_admin_list():
    return {'admin': 'tj'}


# judge if a id exist
def admin_id_exist(admin_id, admin_pwd):
    admin_id_list = get_admin_list()
    return admin_id in admin_id_list.keys() and admin_pwd == admin_id_list[admin_id]


# get users' data as admin
def get_admin_data(form_id, form_status, form_time, form_company, form_email, form_phone):
    df = pd.DataFrame(columns=['id', 'status', 'time', 'company', 'email', 'phone'], dtype=str)

    db_answer = load_db_answer()
    db_inform = load_db_inform()

    # select by form_id
    if form_id and form_id != '':
        if id_exist(form_id):
            db_answer = db_answer.loc[db_answer['id'] == form_id]

            new_row_map = {
                'id': form_id,
                'time': db_answer.loc[db_answer['id'] == form_id, 'time'].values[0],
                'status': db_answer.loc[db_answer['id'] == form_id, 'next_question'].values[0],
                'company': 'none',
                'email': 'none',
                'phone': 'none'
            }

            if new_row_map['status'] == 'finish':
                db_inform = load_db_inform()
                new_row_map['company'] = db_inform.loc[db_inform['id'] == form_id, 'q_company'].values[0]
                new_row_map['email'] = db_inform.loc[db_inform['id'] == form_id, 'q_email'].values[0]
                new_row_map['phone'] = db_inform.loc[db_inform['id'] == form_id, 'q_phone'].values[0]

            df = df.append(pd.Series(new_row_map), ignore_index=True)

            return df
        else:
            return df

    # select by form_status
    if form_status == 'finish':
        db_answer = db_answer[db_answer['next_question'] == 'finish']

        for index, row in db_answer.iterrows():
            new_row = pd.Series({
                'id': row['id'],
                'time': row['time'][0:22],
                'status': '已完成',
                'company': db_inform.loc[db_inform['id'] == row['id'], 'q_company'].values[0],
                'email': db_inform.loc[db_inform['id'] == row['id'], 'q_email'].values[0],
                'phone': db_inform.loc[db_inform['id'] == row['id'], 'q_phone'].values[0]
            })
            df = df.append(new_row, ignore_index=True)

    elif form_status == 'inform':
        db_answer = db_answer[db_answer['next_question'] == 'inform']

        for index, row in db_answer.iterrows():
            new_row = pd.Series({
                'id': row['id'],
                'time': row['time'][0:22],
                'status': '未填写信息',
                'company': 'none',
                'email': 'none',
                'phone': 'none'
            })
            df = df.append(new_row, ignore_index=True)

    else:
        db_answer = db_answer[(db_answer['next_question'] != 'finish') & (db_answer['next_question'] != 'inform')]

        for index, row in db_answer.iterrows():
            new_row = pd.Series({
                'id': row['id'],
                'time': row['time'][0:22],
                'status': row['next_question'],
                'company': 'none',
                'email': 'none',
                'phone': 'none'
            })
            df = df.append(new_row, ignore_index=True)

    # select by form_time
    if form_time != 'all':
        time_map = {
            '2h': datetime.timedelta(hours=2),
            'd': datetime.timedelta(days=1),
            'm': datetime.timedelta(days=30)
        }
        df = df[((datetime.datetime.now() - pd.to_datetime(df['time'])) < time_map[form_time])]

    if form_status != 'finish':
        return df

    # select by form_company, form_email, form_phone
    if form_company and form_company != '':
        df = df[df['company'].str.contains(form_company)]
    if form_email and form_email != '':
        df = df[df['email'].str.contains(form_email)]
    if form_phone and form_phone != '':
        df = df[df['phone'].str.contains(form_phone)]

    return df


# delete user by user_id
def delete_user(user_id='unfinished'):
    if user_id == 'unfinished':
        db_answer = load_db_answer()
        df = db_answer[db_answer['next_question'] != 'finish']
        for user_id in df['id'].values.tolist():
            delete_user(user_id)
        return

    db_answer = load_db_answer()
    db_answer.drop(db_answer.index[(db_answer['id'] == user_id)], inplace=True)
    save_db_answer(db_answer)

    db_inform = load_db_inform()
    db_inform.drop(db_inform.index[(db_inform['id'] == user_id)], inplace=True)
    save_db_inform(db_inform)

    db_score = load_db_score()
    db_score.drop(db_score.index[(db_score['id'] == user_id)], inplace=True)
    save_db_score(db_score)
    return

# recalculate score
def recalculate_score():
    question = read_question()
    score = read_score()

    db_answer = load_db_answer()
    db_score = load_db_score()

    for user_id in db_score['id'].values:
        for score_id in score['score_id'].values.tolist():
            db_score.loc[db_score['id'] == user_id, score_id] = 0

        for question_id in question['question_id'].values.tolist():
            t = db_answer.loc[db_answer['id'] == user_id, question_id].values

            # this question hasn't been answered
            if len(t) == 0 or t[0] == 'none' or t[0] == 'seen':
                continue

            this_score = t[0]
            score_id = question.loc[question['question_id'] == question_id, 'score_id'].values[0]
            weight = question.loc[question['question_id'] == question_id, 'weight'].values[0]
            score_map = get_score_map()
            db_score.loc[db_score['id'] == user_id, score_id] += score_map[this_score] * weight

    save_db_score(db_score)
    return 'Score recalculated!'


# main function
if __name__ == '__main__':
    # get outer parameter
    parser = argparse.ArgumentParser()
    parser.add_argument('-backups', type=int, default=0)

    # back up databases and refresh them
    backups_dir = refresh_database(['db_answer', 'db_inform', 'db_score'], parser.parse_args().backups)
    print('Return from database.py:\r\nBackups in "' + backups_dir + '".')

    # # recalculate score
    # print(recalculate_score())
