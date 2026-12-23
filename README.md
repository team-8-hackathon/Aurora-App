# Welcome to Aurora

The Aurora app is a website designed to inform about the upcoming Aurora Mental Health AI service utilizing blogs, topics, subscriptions, and testimonials. It has been designed and built by Emily Morgan, Freddy Rendon, Gabriel Reiter, Dean Ding, and Ash Iranfar.

<br />

[Aurora Live Link](http://52.23.181.75:5001/)
<br />

## Home Page

![Splash-Page](https://github.com/team-8-hackathon/hackathon/assets/110505182/495d64ab-b2ae-41f5-ab87-9bae7971a835)

<br />

## Blog Page

![Blog-Page](https://github.com/team-8-hackathon/hackathon/assets/110505182/04399003-f363-4156-91c4-0f88763465bb)

<br />

## Admin Dashboard

![Admin-Dashboard](https://github.com/team-8-hackathon/hackathon/assets/110505182/4b77e506-3152-4d6f-9375-6f016b106b6b)

<br />

### Aurora was created with the following languages and frameworks:

<br />

![](https://skillicons.dev/icons?i=py,flask,js,react,redux,sqlite,docker,aws,git,github,githubactions,html,css)

<br />

## Meet the team:

<br />

**Emily Morgan**

[Linkedin](https://www.linkedin.com/in/emily-morgan-7761b1155/)

[Github](https://github.com/mocemmy)

<br />

**Freddy Rendon**

[Linkedin](https://www.linkedin.com/in/freddyrendon/)

[Github](https://github.com/freddyrendon)

<br />

**Gabriel Reiter**

[Linkedin](https://www.linkedin.com/in/gabriel-reiter-7352b2b7/)

[Github](https://github.com/greiter18)

<br />

**Dean Ding**

[Linkedin](https://www.linkedin.com/in/deanding/)

[Github](https://github.com/dingtianding)

<br />

**Ashkaun Iranfar**

[Linkedin](https://www.linkedin.com/in/ashkaun-iranfar-608387220/)

[Github](https://github.com/AIranfar)

<br />

**For additional information please check out the WIKI page on this repo:**

[WIKI](https://github.com/team-8-hackathon/hackathon/wiki/OVERVIEW)

# Team-8-Hackathon

## INSTALLATION (LOCAL)
* `git clone https://github.com/team-8-hackathon/hackathon.git`
### From the root directory
* Copy the settings: `cp .env.example .env`
* Start Postgres: `docker compose -f docker-compose.dev.yml up -d --wait`
* Create a Python 3.12 environment: `python3.12 -m venv .venv && source .venv/bin/activate`
* Install the dependencies: `pip install -r requirements-dev.txt`
* Set up the database: `flask release migrate && flask release seed`
* Start the backend server: `flask run`
* Run the tests: `pytest`
### From the frontend directory: `cd frontend/`
* Install the dependencies: `npm install`
* Start the server: `npm start`
* visit http://localhost:3000/

