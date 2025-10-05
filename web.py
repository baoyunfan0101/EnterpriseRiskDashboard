"""
Module Name: Backend - Web
Project Name: The model for Assessing Risks in Enterprise Digital Transformation
Author: Bao Yunfan
Institution: Tongji University
Illustration: This module contains the main function to deploy the website.
|---------------------------------------------------------------------------------------------------|
|stage                      /           /question   /question   /inform     /radar      /section..  |
|the value of next_question ->q1        ..          q31->       inform->    finish      finish      |
|---------------------------------------------------------------------------------------------------|
"""

import flask
import random

import pandas as pd

from database import *
from gevent import pywsgi

# instantiate flask
app = flask.Flask(__name__)
app.secret_key = 'Tongji'


# average method: rounding of arithmetic mean, can't be 0
def average_method(score_list, digit=2):
    average_score = 0
    for score in score_list:
        average_score += score
    average_score = round((average_score / len(score_list)), digit)
    return average_score if average_score != 0 else 1 / pow(10, digit)


# give a remark of a set of scores
# (threshold: threshold of absolute(score - target), num: maximum number of advantages & shortcomings)
def give_remark(score, target, threshold=2, num=len(get_score_list())):
    df_score = read_score()
    diff = []

    for key, value in score.items():
        former = df_score.loc[df_score['score_id'] == key, 'score_name'].values[0]
        latter = float(value) - target
        diff.append((former, latter))

    diff = sorted(diff, key=lambda x: x[1], reverse=True)

    remark = []
    sum_diff = 0
    # maximum number of advantages & shortcomings
    max_num = min(len(diff), num)

    # find out advantages
    advantages = []
    for i in range(max_num):
        sum_diff += diff[i][1]
        if diff[i][1] >= threshold:
            advantages.append(diff[i][0])

            # the last advantage but not the last diff
            if max_num - 1 == i < len(diff) - 1:

                # if the next diff is also satisfied with the requirement of advantages
                j = i
                while j >= 0 and diff[j + 1][1] >= diff[j][1]:
                    advantages.pop()
                    j -= 1

    # find out shortcomings
    shortcomings = []
    for i in range(len(diff) - 1, len(diff) - max_num - 1, -1):
        if diff[i][1] <= -threshold:
            shortcomings.append(diff[i][0])

            # the last shortcoming but not the last diff
            if 0 < i == len(diff) - max_num:

                # if the next diff is also satisfied with the requirement of advantages
                j = i
                while j < len(diff) and diff[j - 1][1] <= diff[j][1]:
                    shortcomings.pop()
                    j += 1

    if len(advantages) > 0:
        advantage_remark = ''
        for index, value in enumerate(advantages):
            if 0 < index < len(advantages) - 1:
                advantage_remark += ' '
            elif 0 < index == len(advantages) - 1:
                advantage_remark += ' 和 '
            advantage_remark += '“' + value + '”'
        advantage_remark = '您在' + advantage_remark + '方面成绩较为突出，请继续保持！'
        remark.append(advantage_remark)

    if len(shortcomings) > 0:
        shortcoming_remark = ''
        for index, value in enumerate(shortcomings):
            if 0 < index < len(shortcomings) - 1:
                shortcoming_remark += ' '
            elif 0 < index == len(shortcomings) - 1:
                shortcoming_remark += ' 和 '
            shortcoming_remark += '“' + value + '”'
        shortcoming_remark = shortcoming_remark + '方面是您的短板，接下来请把它们作为您着力进步的方向吧。'
        remark.append(shortcoming_remark)

    if len(remark) == 0:
        if sum_diff >= 0:
            remark.append('您目标似乎已经总体实现，请把目光放长远一些吧！')
        else:
            remark.append('看起来您的能力与目标还有不小的差距，请继续努力！')

    return remark


# /
@app.route('/', methods=['GET'])
def root():
    user_id = flask.session.get('user_id')

    # there's no user_id or user_id doesn't exist
    if not user_id or not id_exist(user_id):
        new_id = set_new_id(flask.request.remote_addr)
        flask.session['user_id'] = new_id

    return flask.render_template('startpage.html')


# method for '/go_to_<string:question_id>'
def go_to_method(question_id):
    user_id = flask.session.get('user_id')

    # there's no user_id or user_id doesn't exist
    if not user_id or not id_exist(user_id):
        return flask.redirect('/')

    question_list = get_question_list()
    # if next, consider whether next_question is 'inform' or 'finish'
    if question_id == 'next':
        this_next_question = get_next_question(user_id)
        if this_next_question == 'inform' or this_next_question == 'finish':
            return go_to_method(this_next_question)
        else:
            set_next_question(user_id, question_id)
            return flask.redirect('/question')

    # while answering
    elif question_id == 'last' or (question_id in question_list):
        set_next_question(user_id, question_id)
        return flask.redirect('/question')

    # to be informed
    elif question_id == 'inform':
        uncompleted = check_completed(user_id)
        # all questions completed
        if uncompleted == 'inform':
            set_next_question(user_id, 'inform')
            return flask.redirect('/inform')
        else:
            this_next_question = get_next_question(user_id)

            # arrive here from the last question, so next_question is 'inform' already
            if this_next_question == 'inform':
                set_next_question(user_id, get_question_list()[-1])

            flask.session['complete_flag'] = True
            return flask.redirect('/review')

    # stick to informpage
    # elif question_id == 'stick_to_inform':
    #     set_next_question(user_id, 'inform')
    #     return flask.redirect('/inform')

    # it is abnormal
    elif question_id == 'finish':
        if get_next_question(user_id) == 'finish':
            return flask.redirect('/radar')
        else:
            return flask.redirect('/question')

    else:
        return flask.redirect('/')


# /go_to_<string:question_id>
# (question_id: can be all possibilities of next_question, (as well as 'stick_to_inform'))
@app.route('/go_to_<string:question_id>', methods=['GET'])
def go_to(question_id):
    return go_to_method(question_id)


# /question
@app.route('/question', methods=['GET', 'POST'])
def question():
    user_id = flask.session.get('user_id')

    # there's no user_id or user_id doesn't exist
    if not user_id or not id_exist(user_id):
        return flask.redirect('/')

    # if an answer posted
    if flask.request.method == 'POST':
        answer = flask.request.form.get('question')
        set_answer(user_id, get_next_question(user_id), answer)

        # if click next_question
        if flask.request.form.get('next_question'):
            return go_to_method('next')

        # if click last_question
        elif flask.request.form.get('last_question'):
            return go_to_method('last')

        # if click review
        else:
            return flask.redirect('/review')

    # if get to a new question
    next_question = get_next_question(user_id)

    # to be informed
    if next_question == 'inform':
        return go_to_method('inform')

    # questions finished
    if next_question == 'finish':
        return go_to_method('finish')

    question_data = read_question(next_question)
    question_list = get_question_list()
    answer_data = get_answer(user_id, next_question)

    return flask.render_template(
        'questionpage.html',
        question=question_data,
        last_question=question_list[-1],
        answer=answer_data
    )


# /review
@app.route('/review', methods=['GET'])
def review():
    user_id = flask.session.get('user_id')

    # there's no user_id or user_id doesn't exist
    if not user_id or not id_exist(user_id):
        return flask.redirect('/')

    # if get to review
    all_answer = get_answer(user_id, 'all')

    complete_flag = False
    # if uncompleted
    if flask.session.get('complete_flag'):
        complete_flag = True
        flask.session.pop('complete_flag')

    return flask.render_template('reviewpage.html', answer=all_answer, complete_flag=complete_flag)


# /inform
@app.route('/inform', methods=['GET', 'POST'])
def inform():
    user_id = flask.session.get('user_id')

    # there's no user_id or user_id doesn't exist
    if not user_id or not id_exist(user_id):
        return flask.redirect('/')

    # if an information form posted
    if flask.request.method == 'POST':
        inform_form = {
            'q_capital': flask.request.form.get('q_capital'),
            'q_staff': flask.request.form.get('q_staff'),
            'q_system': flask.request.form.get('q_system'),
            'q_business': flask.request.form.get('q_business'),
            'q_business_specific': flask.request.form.get('q_business_specific'),
            'q_position': flask.request.form.get('q_position'),
            'q_company': flask.request.form.get('q_company'),
            'q_email': flask.request.form.get('q_email'),
            'q_phone': flask.request.form.get('q_phone'),
        }
        if inform_form['q_system'] == 'E':
            inform_form['q_system'] = flask.request.form.get('q_system_other')
        if not inform_form['q_phone']:
            inform_form['q_phone'] = 'none'

        # # previous version: q_contact is a checkbox
        # q_contact = flask.request.form.getlist('q_contact')
        # if 'q_phone' in q_contact:
        #     inform_form['q_phone'] = flask.request.form.get('q_phone')
        # if 'q_email' in q_contact:
        #     inform_form['q_email'] = flask.request.form.get('q_email')

        set_inform(user_id, inform_form)

        # calculate score
        calculate_score(user_id)

        # the only way to reach the result
        set_next_question(user_id, 'finish')

        return flask.redirect('/radar')

    # if get to inform
    next_question = get_next_question(user_id)

    # questions finished
    if next_question == 'finish':
        return go_to_method('finish')

    # answering
    if next_question != 'inform':
        return flask.redirect('/question')

    return flask.render_template('informpage.html')


# /radar
@app.route('/radar', methods=['GET'])
def radar():
    user_id = flask.session.get('user_id')

    # there's no user_id or user_id doesn't exist
    if not user_id or not id_exist(user_id):
        return flask.redirect('/')

    # questions haven't been finished
    next_question = get_next_question(user_id)
    if next_question != 'finish':
        return flask.redirect('/question')

    radar_name = get_section_name('all')

    data = get_score(user_id)
    score_id_list_radar, score_name_list_radar = get_score_list_radar()
    radar_data = [str(average_method([data[j].values[0] for j in i])) for i in score_id_list_radar]
    radar_data = dict(zip(score_name_list_radar, radar_data))

    color = get_color('all')

    return flask.render_template(
        'radar.html',
        radar_name=radar_name,
        data=radar_data,
        color=color
    )


# /section_<string:section_id> (section_id: can be '1', '2', '3')
@app.route('/section_<string:section_id>', methods=['GET'])
def section(section_id):
    user_id = flask.session.get('user_id')

    # there's no user_id or user_id doesn't exist
    if not user_id or not id_exist(user_id):
        return flask.redirect('/')

    # questions haven't been finished
    next_question = get_next_question(user_id)
    if next_question != 'finish':
        return flask.redirect('/question')

    data = get_score(user_id)
    score_list_section = get_score_list_section(section_id)

    # section_id doesn't exist
    if len(score_list_section) == 0:
        return go_to_method('finish')

    section_name = get_section_name(section_id)

    section_data = [str(average_method([data[i].values[0]])) for i in score_list_section]
    section_data = dict(zip(score_list_section, section_data))

    score = read_score()

    color = get_color(section_id)

    target = average_method([get_score(user_id, i) for i in get_score_list_section('0')])
    remark = give_remark(section_data, target, threshold=2, num=3)

    return flask.render_template(
        'section.html',
        section_id=section_id,
        section_name=section_name,
        data=section_data,
        score=score,
        color=color,
        remark=remark
    )


# /section_specific_<string:section_id> (section_id: can be '1', '2', '3')
@app.route('/section_specific_<string:section_id>', methods=['GET'])
def section_specific(section_id):
    user_id = flask.session.get('user_id')

    # there's no user_id or user_id doesn't exist
    if not user_id or not id_exist(user_id):
        return flask.redirect('/')

    # questions haven't been finished
    next_question = get_next_question(user_id)
    if next_question != 'finish':
        return flask.redirect('/question')

    data = get_score(user_id)
    score_list_section = get_score_list_section(section_id)

    # section_id doesn't exist
    if len(score_list_section) == 0:
        return go_to_method('finish')

    section_name = get_section_name(section_id)

    section_data = [str(average_method([data[i].values[0]])) for i in score_list_section]
    section_data = dict(zip(score_list_section, section_data))

    score = read_score()

    color = get_color(section_id)

    return flask.render_template(
        'section_specific.html',
        section_id=section_id,
        section_name=section_name,
        data=section_data,
        score=score,
        color=color
    )


# /section_percentile_<string:section_id> (section_id: can be '1', '2', '3')
@app.route('/section_percentile_<string:section_id>', methods=['GET'])
def section_percentile(section_id):
    user_id = flask.session.get('user_id')

    # there's no user_id or user_id doesn't exist
    if not user_id or not id_exist(user_id):
        return flask.redirect('/')

    # questions haven't been finished
    next_question = get_next_question(user_id)
    if next_question != 'finish':
        return flask.redirect('/question')

    data = get_score(user_id)
    score_list_section = get_score_list_section(section_id)

    # section_id doesn't exist
    if len(score_list_section) == 0:
        return go_to_method('finish')

    section_name = get_section_name(section_id)

    section_data = [str(average_method([data[i].values[0]])) for i in score_list_section]
    section_data = dict(zip(score_list_section, section_data))

    score = read_score()

    color = get_color(section_id)

    percentile = get_percentile(user_id)

    return flask.render_template(
        'section_percentile.html',
        section_id=section_id,
        section_name=section_name,
        data=section_data,
        score=score,
        color=color,
        percentile=percentile
    )


# /exit
@app.route('/exit', methods=['GET'])
def my_exit():
    flask.session.clear()
    return flask.redirect('/')


"""
admin operation
"""


# /admin
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    # if a form posted
    if flask.request.method == 'POST':
        form_flag = flask.request.form.get('form_flag')

        # if it is sign_in form
        if form_flag == 'sign_in':
            admin_id = flask.request.form.get('admin_id')
            admin_pwd = flask.request.form.get('admin_pwd')

            if admin_id_exist(admin_id, admin_pwd):
                flask.session['sign_in_flag'] = True
                admin_data = get_admin_data(
                    None,
                    'finish',
                    '2h',
                    None,
                    None,
                    None
                )
                return flask.render_template(
                    'admin.html',
                    admin_data=admin_data,
                    sign_in_flag=1
                )
            else:
                return flask.render_template(
                    'admin.html',
                    admin_data=pd.DataFrame(),
                    sign_in_flag=-1
                )

        # if it is search form
        elif form_flag == 'search':
            form_id = flask.request.form.get('form_id')
            form_status = flask.request.form.get('form_status')
            form_time = flask.request.form.get('form_time')
            form_company = flask.request.form.get('form_company')
            form_email = flask.request.form.get('form_email')
            form_phone = flask.request.form.get('form_phone')

            admin_data = get_admin_data(
                form_id,
                form_status,
                form_time,
                form_company,
                form_email,
                form_phone
            )
            return flask.render_template(
                'admin.html',
                admin_data=admin_data,
                sign_in_flag=1,
                form_id=form_id,
                form_status=form_status,
                form_time=form_time,
                form_company=form_company,
                form_email=form_email,
                form_phone=form_phone
            )

        # something wrong there
        else:
            return flask.redirect('/exit')

    # if try to sign in as an admin
    sign_in_flag = flask.session.get('sign_in_flag')

    # if doesn't sign in as an admin
    if not sign_in_flag:
        return flask.render_template(
            'admin.html',
            admin_data=pd.DataFrame(),
            sign_in_flag=0
        )

    # if getting form
    admin_data = get_admin_data(
        None,
        'finish',
        '2h',
        None,
        None,
        None
    )
    return flask.render_template(
        'admin.html',
        admin_data=admin_data,
        sign_in_flag=1
    )


# /download_<string:database>
@app.route('/download_<string:database>', methods=['GET'])
def download(database):
    sign_in_flag = flask.session.get('sign_in_flag')

    # if doesn't sign in as an admin
    if not sign_in_flag:
        return flask.redirect('/admin')

    directory = './'
    try:
        response = flask.make_response(
            flask.send_from_directory(directory, database + '.csv', as_attachment=True)
        )
        return response
    except Exception as e:
        return 'There are something wrong with "' + database + '"! Return message: ' + "{}".format(e)

# /backup
@app.route('/backup', methods=['GET'])
def backup():
    sign_in_flag = flask.session.get('sign_in_flag')

    # if doesn't sign in as an admin
    if not sign_in_flag:
        return flask.redirect('/admin')

    res = back_up_database(['db_answer', 'db_inform', 'db_score'])
    return res

# /mimic_<string:user_id>
@app.route('/mimic_<string:user_id>', methods=['GET'])
def mimic(user_id):
    sign_in_flag = flask.session.get('sign_in_flag')

    # if doesn't sign in as an admin
    if not sign_in_flag:
        return flask.redirect('/admin')

    # if user_id doesn't exist
    if not id_exist(user_id):
        return 'The user whose score you are searching is nonexistent!'

    flask.session['user_id'] = user_id

    return go_to_method(get_next_question(user_id))

# /delete_<string:user_id>
@app.route('/delete_<string:user_id>', methods=['GET'])
def delete(user_id):
    sign_in_flag = flask.session.get('sign_in_flag')

    # if doesn't sign in as an admin
    if not sign_in_flag:
        return flask.redirect('/admin')

    # if user_id doesn't exist
    if user_id != 'unfinished' and not id_exist(user_id):
        return 'The user whose score you are searching is nonexistent!'

    delete_user(user_id)
    return flask.redirect('/admin')


# /random_complete: admin operation for debugging
@app.route('/random_complete', methods=['GET'])
def random_complete():
    user_id = flask.session.get('user_id')

    # there's no user_id or user_id doesn't exist
    if not user_id or not id_exist(user_id):
        return flask.redirect('/')

    # if not answering
    next_question = get_next_question(user_id)
    if next_question == 'inform' or next_question == 'finish':
        return go_to_method(next_question)

    for question_id in get_question_list():
        this_answer = get_answer(user_id, question_id)
        if this_answer == 'none' or this_answer == 'seen':
            answer_list = ['A', 'B', 'C', 'D', 'E']
            set_answer(user_id, question_id, answer_list[random.randint(0, 4)])

    return flask.redirect('/review')


# main function
if __name__ == '__main__':
    # start web sever while debugging
    app.run(debug=True)

    # # on the server
    # server = pywsgi.WSGIServer(('0.0.0.0', 8884), app)
    # server.serve_forever()
