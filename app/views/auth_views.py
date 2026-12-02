"""
    Autor: Sofija Jovanović

    Modul sadrži Django view funkcije za autentikaciju korisnika.

    Obuhvata:
    - prijavu korisnika;
    - odjavu korisnika;
    - registraciju novih korisnika;
    - validaciju korisničkog imena, email adrese i lozinke;
    - preusmeravanje korisnika na odgovarajuće stranice
      u zavisnosti od njegove uloge.
"""

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password

from app.models import BlockList


def show_index(request):
    """
           Autor: Sofija Jovanović

           **Opis:**

           GET: Prikazuje početnu stranicu sa formom za prijavu korisnika.

           Ako je korisnik već prijavljen, preusmerava ga na odgovarajuću
           stranicu:
           - administratora na stranicu za upravljanje korisnicima;
           - običnog korisnika na korisnički dashboard.

           POST: Obrađuje podatke unete u formu za prijavu.

           Proverava:
           - da li su korisničko ime i lozinka uneti;
           - da li korisnik sa prosleđenim korisničkim imenom postoji;
           - da li je uneta lozinka ispravna.

           Nakon uspešne prijave administrator se preusmerava na stranicu
           za upravljanje korisnicima, dok se običan korisnik preusmerava
           na korisnički dashboard.

           U slučaju neuspešne prijave ponovo prikazuje početnu stranicu
           sa odgovarajućom porukom o grešci.

           **Template:**

           :template:`index.html`
       """
    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect("admin_users")
        else:
            return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        if not username or not password:
            return render(request, "index.html", {
                "error": "All fields are required"
            })

        if not User.objects.filter(username=username).exists():
            return render(request, "index.html", {
                "error": "User with this username does not exist"
            })

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            if user.is_superuser:
                return redirect("admin_users")
            else:
                return redirect("dashboard")

        return render(request, "index.html", {
            "error": "Incorrect password"
        })

    return render(request, "index.html")

def show_logout(request):
    """
        Autor: Sofija Jovanović

        **Opis:**

        Odjavljuje trenutno prijavljenog korisnika iz sistema.

        Nakon odjave korisnik se preusmerava na početnu stranicu
        sa formom za prijavu.
    """
    logout(request)
    return redirect("index")

def show_register(request):
    """
            Autor: Sofija Jovanović

            **Opis:**

            GET: Prikazuje stranicu sa formom za registraciju novog korisnika.

            Ako je korisnik već prijavljen, preusmerava ga na odgovarajuću
            stranicu:
            - administratora na stranicu za upravljanje korisnicima;
            - običnog korisnika na korisnički dashboard.

            POST: Obrađuje podatke unete u formu za registraciju.

            Proverava:
            - da li su sva obavezna polja popunjena;
            - da li je email adresa u ispravnom formatu;
            - da li se lozinka i potvrda lozinke podudaraju;
            - da li lozinka ispunjava Django pravila validacije;
            - da li korisničko ime već postoji;
            - da li email adresa već pripada postojećem korisniku;
            - da li se email adresa nalazi na listi blokiranih korisnika.

            Za validaciju lozinke kreira se privremeni User objekat, kako bi
            bilo moguće proveriti sličnost lozinke sa korisničkim imenom
            i email adresom.

            Nakon uspešne validacije kreira se novi korisnik korišćenjem
            Django autentikacionog sistema i korisnik se preusmerava na
            početnu stranicu.

            U slučaju greške ponovo se prikazuje registraciona forma
            sa odgovarajućom porukom.

            **Template:**

            :template:`register.html`
        """
    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect("admin_users")
        else:
            return redirect("dashboard")
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirmpass = request.POST.get("confirmpass")

        if not username or not email or not password or not confirmpass:
            return render(request, "register.html", {
                "error": "All fields are required"
            })

        try:
            validate_email(email)
        except ValidationError:
            return render(request, "register.html", {
                "error": "Invalid email format"
            })

        if password != confirmpass:
            return render(request, "register.html", {
                "error": "Passwords do not match"
            })

        temporary_user = User(
            username=username,
            email=email
        )

        try:
            validate_password(
                password,
                user=temporary_user
            )
        except ValidationError as e:
            return render(request, "register.html", {
                "error": e.messages[0]
            })

        if User.objects.filter(username=username).exists():
            return render(request, "register.html", {
                "error": "Username already exists"
            })

        if User.objects.filter(email=email).exists():
            return render(request, "register.html", {
                "error": "Email already exists"
            })

        if BlockList.objects.filter(email=email).exists():
            return render(request, "register.html", {
                "error": "This email is blocked"
            })

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        return redirect("index")

    return render(request, "register.html")




