from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    PasswordField,
    SubmitField,
    DateField,
    TimeField,
    SelectField,
)

from wtforms.validators import DataRequired, Length


class LoginForm(FlaskForm):
    """Form used by patients to log in."""

    username = StringField(
        "Username",
        validators=[
            DataRequired(),
            Length(min=3, max=50)
        ]
    )

    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            Length(min=8, max=128)
        ]
    )

    submit = SubmitField("Log In")


class AppointmentForm(FlaskForm):
    """Form used by patients to request an appointment."""

    appointment_date = DateField(
        "Appointment Date",
        format="%Y-%m-%d",
        validators=[DataRequired()]
    )

    appointment_time = TimeField(
        "Appointment Time",
        format="%H:%M",
        validators=[DataRequired()]
    )

    reason = SelectField(
        "Reason for Visit",
        choices=[
            ("checkup", "Routine Check-up"),
            ("cleaning", "Dental Cleaning"),
            ("toothache", "Toothache"),
            ("consultation", "Dental Consultation"),
        ],
        validators=[DataRequired()]
    )

    submit = SubmitField("Book Appointment")