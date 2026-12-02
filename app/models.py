"""
    Autor: Mihajlo Sićović, Sofija Jovanović

    Sve tabele modela izvedene iz Django Model klase.
"""

from django.conf import settings
from django.db import models

# Create your models here.


class BlockList(models.Model):
    """
        Sadrži podatke o blokiranim korisnicima. Kada administrator blokira korisnika,
        njegov nalog se briše, a email se čuva u ovoj tabeli kako bi se sprečilo ponovno
        registrovanje sa istim podacima.
    """
    idblock_list = models.AutoField(db_column='idBLOCK_LIST', primary_key=True)  # Field name made lowercase.
    username = models.CharField(max_length=45)
    email = models.CharField(unique=True, max_length=45)

    class Meta:
        managed = True
        db_table = 'block_list'


class Collection(models.Model):
    """
        Sadrži podatke o kolekcijama stikera koje grupišu stikere po tematici ili tipu.
        Administrator ima mogućnost kreiranja i upravljanja kolekcijama, kao i određivanja
        da li je kolekcija aktivna i dostupna za osvajanje u igri.
    """
    idcollection = models.AutoField(db_column='idCOLLECTION', primary_key=True)  # Field name made lowercase.
    name = models.CharField(unique=True, max_length=45)
    active = models.IntegerField()

    class Meta:
        managed = True
        db_table = 'collection'


class Sticker(models.Model):
    """
        Sadrži podatke o stikerima koji se mogu osvajati igranjem igre ili razmenjivati između korisnika.
        Svaki stiker pripada određenoj kolekciji i ima definisanu retkost (common, rare, epic),
        koja zavisi od težine igre i postignutog rezultata.
    """
    idsticker = models.AutoField(db_column='idSTICKER', primary_key=True)  # Field name made lowercase.
    name = models.CharField(max_length=50)
    rarity = models.CharField(max_length=20)
    src = models.CharField(max_length=100)
    collection = models.ForeignKey(Collection, models.CASCADE, db_column='collection')

    class Meta:
        managed = True
        db_table = 'sticker'


class HasSticker(models.Model):
    """
        Predstavlja vezu između korisnika i stikera koje poseduje. Ova tabela omogućava
        praćenje kolekcije svakog korisnika, uključujući i broj kopija određenog stikera,
        što je važno za razmenu stikera između korisnika.
    """
    iduser = models.ForeignKey(settings.AUTH_USER_MODEL, models.CASCADE, db_column='idUSER')  # Field name made lowercase.
    idsticker = models.ForeignKey('Sticker', models.CASCADE,
                                  db_column='idSTICKER')  # Field name made lowercase.
    quantity = models.IntegerField()

    class Meta:
        managed = True
        db_table = 'has_sticker'


class Trade(models.Model):
    """
        Sadrži podatke o zahtevima za razmenu stikera između korisnika.
        Jedan korisnik može poslati zahtev drugom korisniku birajući jedan svoj i jedan njegov stiker.
        Razmena se realizuje tek nakon prihvatanja zahteva od strane drugog korisnika.
    """
    idtrade = models.AutoField(db_column='idTRADE', primary_key=True)  # Field name made lowercase.
    user_sender = models.ForeignKey(settings.AUTH_USER_MODEL, models.CASCADE, db_column='user_sender')
    user_receiver = models.ForeignKey(settings.AUTH_USER_MODEL, models.CASCADE, db_column='user_receiver', related_name='trade_user_receiver_set')
    sticker_sender = models.ForeignKey(Sticker, models.CASCADE, db_column='sticker_sender')
    sticker_receiver = models.ForeignKey(Sticker, models.CASCADE, db_column='sticker_receiver', related_name='trade_sticker_receiver_set')
    created_at = models.DateTimeField()

    class Meta:
        managed = True
        db_table = 'trade'


class Leaderboard(models.Model):
    """
        Sadrži podatke o rezultatima korisnika u igri, koji se koriste za prikaz rang liste.
        Rang lista omogućava poređenje rezultata između korisnika i može se filtrirati po
        vremenskom periodu i težini igre.
    """
    idleaderboard = models.AutoField(db_column='idLEADERBOARD', primary_key=True)  # Field name made lowercase.
    score = models.IntegerField()
    finished_at = models.DateTimeField()
    iduser = models.ForeignKey(settings.AUTH_USER_MODEL, models.CASCADE, db_column='idUSER')  # Field name made lowercase.
    difficulty = models.CharField(max_length=20)

    class Meta:
        managed = True
        db_table = 'leaderboard'
