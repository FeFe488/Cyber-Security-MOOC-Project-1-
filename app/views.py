
from django.shortcuts import render, redirect
from django.db import connection
from django.contrib.auth import login
from django.contrib.auth.models import User
from .models import Note
from django.http import HttpResponse
from django.utils.safestring import mark_safe
from django.utils.html import escape
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required

def unsafe_login(request):
    msg = ""
    login_attempts= request.session.get("login_attempts", 0)
    
    if request.method == "POST":
        username= request.POST.get("username")
        password= request.POST.get("password")

        #--- FIX FLAW 5: Identification and Authentication Failures (A07:2021)
        #if login_attempts >= 3:
        #    return HttpResponse("Account blocked. Too many wrong login tries!", status= 403)

        #--- FLAW 1: Injection (A03:2021)
        #--- Permits authentication by e.g. ' OR 1=1 -- in either field.
        query = f"SELECT * FROM auth_user WHERE username='{username}' AND password='{password}'"
        
        with connection.cursor() as cursor:
            cursor.execute(query)
            user_data = cursor.fetchone()
            
        if user_data:
            user= User.objects.get(username= user_data[4]) 
            login(request, user)
            request.session["login_attempts"]=0
            return redirect("secret")
        else:
            msg = "Login failed!"
            request.session["login_attempts"] = login_attempts + 1

        #--- FLAW 5: Identification and Authentication Failures (A07:2021)
        shown_username= username if username else "unknown"
        print(f"Login failed: Login Try Nr. {login_attempts} for User {shown_username}")

        #--- FIX FLAW 1: Injection (A03:2021)
        #user= authenticate(request, username=username, password=password)
        #if user is not None:
        #    login(request, user)
        #    request.session["login_attempts"]=0  
        #    return redirect("secret")
        #else:
        #    msg = "Login failed!"
        #    request.session["login_attempts"] = login_attempts + 1

    return render(request, 'app/login.html', {'msg':msg})

@login_required
def secret_notes(request):
    all_notes= Note.objects.all() 
    return render(request, 'app/secret.html', {'notes': all_notes})

@login_required
def view_note(request, note_id):
    note = Note.objects.get(id=note_id)

    style = """
    <style>
        body {font-family: Arial, Helvetica, sans-serif; background-color: #f4f4f4; display: flex; flex-direction: column; justify-content: center; align-items: center; min-height: 100vh; margin: 0; }
        .container { background-color: white; padding: 45px; border-radius: 6px; box-shadow: 0 5px 10px rgba(0,0,0,0.2); width: 95%; max-width: 560px; border-top: 6px solid black; text-align: center; }
        h1 {color:#003399; font-size: 25px; margin-top: 0; margin-bottom: 25px; }
        p.content {color:#333; font-size: 15px;line-height: 1.6; background: #f9f9f9; padding: 16px; border: 2px solid #eee;border-radius: 4px; text-align: left; }
        .footer-info {color:#666; font-size: 15px; margin-top: 16px; font-style: italic;}
        a.btn {display: inline-block; margin-top: 25px; color: #003399; text-decoration: none; font-weight: bold;}
        a.btn:hover {text-decoration: underline;}
    </style>
    """

    
    #--- FLAW 2: Broken Access Control (A01:2021)
    access= True
    
    #--- FIX FLAW 2: Broken Access Control (A01:2021)
    #access= (note.owner==request.user)
    #if not access:
    #    access_denied_html = f"<html><head><title>Access Denied</title>{style}</head><body><div class='container'><h1 style='color: #d9534f;'>Access Denied</h1><p class='content' style='text-align: center;'>You do not have permission to view this document.</p> <a href='/secret/' class='btn'>Back to List </a></div><div class='footer-info'>Owner: {note.owner.username} </div></body></html>"
    #    return HttpResponse(access_denied_html, status=403)


    #--- FLAW 3: Stored Cross-Site Scripting (A03:2021) by using mark_safe
    unsafe_html= f"<html><head><title>Document {note.id}</title>{style}</head><body><div class= 'container'> <h1>Document {note.id}</h1><p class='content'> {mark_safe(note.content)} </p><a href='/secret/' class='btn'> Back to List </a></div><div class= 'footer-info'>Owner: {note.owner.username}</div> </body> </html>"
    return HttpResponse(unsafe_html)

    #--- FIX FLAW 3: Stored Cross-Site Scripting (A03:2021) by using escape
    #secure_html= f"<html> <head> <title>Document {note.id}</title>{style}</head><body><div class='container'><h1>Document {note.id}</h1> <p class='content'>{escape(note.content)}</p> <a href='/secret/' class='btn'> Back to List </a></div><div class='footer-info'>Owner: {note.owner.username}</div> </body> </html>"
    #return HttpResponse(secure_html)


@login_required
def add_note(request):

    if request.method == "POST":
        content= request.POST.get("content")
        Note.objects.create(owner=request.user, content= content)
        return redirect("secret")

    return render(request, "app/add_note.html")