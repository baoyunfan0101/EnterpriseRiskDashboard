"""
Test - Web Test
Deploy the website locally.
"""
import flask
import datetime
import pandas as pd

# instantiate flask
app = flask.Flask(__name__)
app.secret_key = 'Tongji'

# /
@app.route('/', methods=['GET', 'POST'])
def root():
    return flask.render_template('reviewpage.html', answer = ['a', 'b', 'c'])

# /inform
@app.route('/inform', methods=['GET', 'POST'])
def inform():
    # if an information form posted
    if flask.request.method == 'POST':
        q_capital = flask.request.form.get('q_capital')
        q_staff = flask.request.form.get('q_staff')
        q_system = flask.request.form.get('q_system')
        if q_system == 'E':
            q_system = flask.request.form.get('q_system_other')
        q_business = flask.request.form.get('q_business')
        q_position = flask.request.form.get('q_position')
        q_contact = flask.request.form.getlist('q_contact')
        q_phone = flask.request.form.get('q_phone')
        q_email = flask.request.form.get('q_email')
        print(q_capital)
        print(q_staff)
        print(q_system)
        print(q_business)
        print(q_position)
        print(q_contact)
        print(q_phone)
        print(q_email)
        return flask.redirect('/')
    return flask.redirect('/')

# main function
if __name__ == '__main__':
    # start web sever
    app.run(debug=True)
