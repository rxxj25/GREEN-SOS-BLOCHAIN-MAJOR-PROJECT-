from django.shortcuts import render
from django.template import RequestContext
from django.contrib import messages
from django.http import HttpResponse
from django.core.files.storage import FileSystemStorage
import os
from datetime import date
import json
from web3 import Web3, HTTPProvider
import io
import base64
import numpy as np
import matplotlib.pyplot as plt
import ipfsApi
import timeit
import pyaes, pbkdf2, binascii, os, secrets
import hashlib

global username
global contract, web3
global donorList, shelterList, userList, panicList
api = ipfsApi.Client(host='http://127.0.0.1', port=5001)

def getRingSignature():#function to generate ring signature
    P = 23
    G = 9
    x1 = 12
    x2 = 23
    y1, y2 = pow(G, x1) % P, pow(G, x2) % P
    share1, share2 = pow(y2, x1) % P, pow(y1, x2) % P
    return share1

#generate encryption key using ring signature
def getKey(ring): 
    password = "s3cr3t*c0d3"
    passwordSalt = str(ring)#get AES key using diffie
    key = pbkdf2.PBKDF2(password, passwordSalt).read(32)
    return key

#encrypt file using ring signature
def encrypt(plaintext, key):
    aes = pyaes.AESModeOfOperationCTR(getKey(key), pyaes.Counter(31129547035000047302952433967654195398124239844566322884172163637846056248223))
    ciphertext = aes.encrypt(plaintext)
    return ciphertext

#decrypt file using ring signature
def decrypt(enc, key): 
    aes = pyaes.AESModeOfOperationCTR(getKey(key), pyaes.Counter(31129547035000047302952433967654195398124239844566322884172163637846056248223))
    decrypted = aes.decrypt(enc)
    return decrypted

#function to call contract
def getContract():
    global contract, web3
    blockchain_address = 'http://127.0.0.1:9545'
    web3 = Web3(HTTPProvider(blockchain_address))
    web3.eth.defaultAccount = web3.eth.accounts[0]
    compiled_contract_path = 'GreenSOS.json' #GreenSOS contract file
    deployed_contract_address = '0x0f90FF8D4dEF67686875A485a705c380481920C7' #contract address
    with open(compiled_contract_path) as file:
        contract_json = json.load(file)  # load contract info as JSON
        contract_abi = contract_json['abi']  # fetch contract's abi - necessary to call its functions
    file.close()
    contract = web3.eth.contract(address=deployed_contract_address, abi=contract_abi)
getContract()

def getDonorList():
    global donorList, contract
    donorList = []
    count = contract.functions.getDonationCount().call()
    for i in range(0, count):
        donor = contract.functions.getDonorName(i).call()
        amt = contract.functions.getAmount(i).call()
        dd = contract.functions.getDonateDate(i).call()
        donorList.append([donor, amt, dd])

def getShelterList():
    global shelterList, contract
    shelterList = []
    count = contract.functions.getShelterCount().call()
    for i in range(0, count):
        name = contract.functions.getShelterName(i).call()
        address = contract.functions.getShelterAddress(i).call()
        beds = contract.functions.getBeds(i).call()
        score = contract.functions.getScore(i).call()
        shelterList.append([name, address, beds, score])

def getPanicList():
    global panicList, contract
    panicList = []
    count = contract.functions.getPanicCount().call()
    for i in range(0, count):
        name = contract.functions.getSurvivorName(i).call()
        location = contract.functions.getLocation(i).call()
        report = contract.functions.getPanicReport(i).call()
        status = contract.functions.getStatus(i).call()
        dd = contract.functions.getPanicDate(i).call()
        panicList.append([name, location, report, status, dd])

def getUserList():
    global userList, contract
    userList = []
    count = contract.functions.getUserCount().call()
    for i in range(0, count):
        name = contract.functions.getUsername(i).call()
        password = contract.functions.getPassword(i).call()
        phone = contract.functions.getPhone(i).call()
        utype = contract.functions.getUserType(i).call()
        userList.append([name, password, phone, utype])          
        
getDonorList()
getShelterList()
getPanicList()
getUserList()

def Download(request):
    if request.method == 'GET':
        file = request.GET.get('file', False)
        hashcode = request.GET.get('code', False)
        data = api.get_pyobj(hashcode)
        signature = getRingSignature()
        data = decrypt(data, signature)
        response = HttpResponse(data,content_type='application/force-download')
        response['Content-Disposition'] = 'attachment; filename='+file
        return response

def UpdateStatus(request):
    if request.method == 'GET':
        global contract, panicList
        file = request.GET.get('file', False)
        file = int(file)
        contract.functions.updateStatus(file, "Rescued").transact()
        ulist = panicList[file]
        ulist[3] = "Rescued"
        context= {'data':"<font size=3 color=blue>Selected survivor rescued details updated to Blockchain</font>"}        
        return render(request,'EmployeeScreen.html', context)

def UserMap(request):
    if request.method == 'GET':
        name = request.GET.get('file', False)
        output = '<iframe width="625" height="650" frameborder="0" scrolling="no" marginheight="0" marginwidth="0" src="https://maps.google.com/maps?q='+name+'&amp;ie=UTF8&amp;&amp;output=embed"></iframe><br/>'
        context= {'data':output}
        return render(request, 'EmployeeScreen.html', context)    

def ViewAlert(request):
    if request.method == 'GET':
        global panicList, username
        output = '<table border=1 align=center>'
        output+='<tr><th><font size=3 color=black>Survivor Name</font></th>'
        output+='<th><font size=3 color=black>Panic Reason</font></th>'
        output+='<th><font size=3 color=black>Location</font></th>'
        output+='<th><font size=3 color=black>Status</font></th>'
        output+='<th><font size=3 color=black>Alert Raised Date</font></th>'
        output+='<th><font size=3 color=blue>Download Report</font></th>'
        output+='<th><font size=3 color=blue>Update Status</font></th>'
        output+='<th><font size=3 color=blue>View on Map</font></th></tr>'
        print(panicList)
        for i in range(len(panicList)):
            plist = panicList[i]
            if plist[3] == "Pending":
                details = plist[2].split("#")
                reason = details[0]
                file = details[1]
                hashcode = details[2]
                output+='<tr><td><font size=3 color=black>'+plist[0]+'</font></td>'
                output+='<td><font size=3 color=black>'+reason+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[1]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[3]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[4]+'</font></td>'
                output+='<td><a href=\'Download?file='+file+'&code='+hashcode+'\'><font size=3 color=red>Click to Download</font></a></td>'
                output+='<td><a href=\'UpdateStatus?file='+str(i)+'\'><font size=3 color=blue>Update Rescue Status</font></a></td>'
                output+='<td><a href=\'UserMap?file='+plist[1]+'\'><font size=3 color=blue>View Map</font></a></td></tr>'
            else:
                details = plist[2].split("#")
                reason = details[0]
                file = details[1]
                hashcode = details[2]
                output+='<tr><td><font size=3 color=black>'+plist[0]+'</font></td>'
                output+='<td><font size=3 color=black>'+reason+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[1]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[3]+'</font></td>'
                output+='<td><font size=3 color=black>'+plist[4]+'</font></td>'
                output+='<td><a href=\'Download?file='+file+'&code='+hashcode+'\'><font size=3 color=red>Click to Download</font></a></td>'
                output+='<td><font size=3 color=blue>Task Completed</font></td>'
                output+='<td><a href=\'UserMap?file='+plist[1]+'\'><font size=3 color=blue>View Map</font></a></td></tr>'
        output += "</table><br/><br/><br/><br/>"
        context= {'data':output}        
        return render(request,'UserScreen.html', context)

def RaiseAlertAction(request):
    if request.method == 'POST':
        global panicList, username
        reason = request.POST.get('t1', False)
        location = request.POST.get('t2', False)
        myfile = request.FILES['t3'].read()
        fname = request.FILES['t3'].name
        signature = getRingSignature()
        myfile = encrypt(myfile, signature)
        hashcode = api.add_pyobj(myfile)
        dd = str(date.today())
        details = reason+"#"+fname+"#"+hashcode
        msg = contract.functions.createPanic(username, location, details, "Pending", dd).transact()
        tx_receipt = web3.eth.waitForTransactionReceipt(msg)
        panicList.append([username, location, details, "Pending", dd])
        context= {'data':'Your panic alert report successfully sent to Volunteer'}
        return render(request, 'RaiseAlert.html', context)    

def RaiseAlert(request):
    if request.method == 'GET':
       return render(request, 'RaiseAlert.html', {})        

def ViewDonorShelter(request):
    if request.method == 'GET':
        global shelterList, username
        output = '<table border=1 align=center>'
        output+='<tr><th><font size=3 color=black>Shelter Name</font></th>'
        output+='<th><font size=3 color=black>Address</font></th>'
        output+='<th><font size=3 color=black>Number of Beds</font></th>'
        output+='<th><font size=3 color=black>Score</font></th></tr>'
        for i in range(len(shelterList)):
            ulist = shelterList[i]
            output+='<tr><td><font size=3 color=black>'+ulist[0]+'</font></td>'
            output+='<td><font size=3 color=black>'+ulist[1]+'</font></td>'
            output+='<td><font size=3 color=black>'+ulist[2]+'</font></td>'
            output+='<td><font size=3 color=black>'+ulist[3]+'</font></td></tr>'            
        output += "</table><br/><br/><br/><br/>"
        context= {'data':output}        
        return render(request,'DonorScreen.html', context)

def DonateAmountAction(request):
    if request.method == 'POST':
        global donorList, username
        amount = request.POST.get('t1', False)
        dd = str(date.today())
        msg = contract.functions.createDonation(username, amount, dd).transact()
        tx_receipt = web3.eth.waitForTransactionReceipt(msg)
        donorList.append([username, amount, dd])
        context= {'data':'Your donation details added to Blockchain with below hashcode & transaction details <br/>'+str(tx_receipt)}
        return render(request, 'DonateAmount.html', context)
        
def DonateAmount(request):
    if request.method == 'GET':
       return render(request, 'DonateAmount.html', {})        


def ViewShelter(request):
    if request.method == 'GET':
        global shelterList, username
        output = '<table border=1 align=center>'
        output+='<tr><th><font size=3 color=black>Shelter Name</font></th>'
        output+='<th><font size=3 color=black>Address</font></th>'
        output+='<th><font size=3 color=black>Number of Beds</font></th>'
        output+='<th><font size=3 color=black>Score</font></th></tr>'
        for i in range(len(shelterList)):
            ulist = shelterList[i]
            output+='<tr><td><font size=3 color=black>'+ulist[0]+'</font></td>'
            output+='<td><font size=3 color=black>'+ulist[1]+'</font></td>'
            output+='<td><font size=3 color=black>'+ulist[2]+'</font></td>'
            output+='<td><font size=3 color=black>'+ulist[3]+'</font></td></tr>'            
        output += "</table><br/><br/><br/><br/>"
        context= {'data':output}        
        return render(request,'AdminScreen.html', context)

def ViewDonation(request):
    if request.method == 'GET':
        global donorList, username
        output = '<table border=1 align=center>'
        output+='<tr><th><font size=3 color=black>Donor Name</font></th>'
        output+='<th><font size=3 color=black>Amount</font></th>'
        output+='<th><font size=3 color=black>Donation Date</font></th></tr>'
        for i in range(len(donorList)):
            ulist = donorList[i]
            output+='<tr><td><font size=3 color=black>'+ulist[0]+'</font></td>'
            output+='<td><font size=3 color=black>'+ulist[1]+'</font></td>'
            output+='<td><font size=3 color=black>'+ulist[2]+'</font></td></tr>'            
        output += "</table><br/><br/><br/><br/>"
        context= {'data':output}        
        return render(request,'AdminScreen.html', context)    

def AddShelterAction(request):
    if request.method == 'POST':
        global userList
        name = request.POST.get('t1', False)
        address = request.POST.get('t2', False)
        bed = request.POST.get('t3', False)
        score = request.POST.get('t4', False)
        msg = contract.functions.createShelter(name, address, bed, score).transact()
        tx_receipt = web3.eth.waitForTransactionReceipt(msg)
        shelterList.append([name, address, bed, score])
        context= {'data':'New shelter details added to Blockchain with below hashcode & transaction details <br/>'+str(tx_receipt)}
        return render(request, 'AddShelter.html', context)
        
def AddShelter(request):
    if request.method == 'GET':
       return render(request, 'AddShelter.html', {})        

def AddVolunteerAction(request):
    if request.method == 'POST':
        global userList
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        phone = request.POST.get('t3', False)
        utype = request.POST.get('t4', False)
        status = "none"
        for i in range(len(userList)):
            user = userList[i]
            if username == user[0]:
                status = "exists"
                break
        if status == "none":
            msg = contract.functions.createUser(username, password, phone, utype).transact()
            tx_receipt = web3.eth.waitForTransactionReceipt(msg)
            userList.append([username, password, phone, utype])
            context= {'data':'Given Employee Details Added to Blockchain with below verification hashcode & transaction details <br/>'+str(tx_receipt)}
            return render(request, 'AddVolunteer.html', context)
        else:
            context= {'data':'Given username already exists'}
            return render(request, 'AddVolunteer.html', context)      

def AddVolunteer(request):
    if request.method == 'GET':
       return render(request, 'AddVolunteer.html', {})     

def index(request):
    if request.method == 'GET':
       return render(request, 'index.html', {})    

def UserLogin(request):
    if request.method == 'GET':
       return render(request, 'UserLogin.html', {})

def AdminLogin(request):
    if request.method == 'GET':
       return render(request, 'AdminLogin.html', {})    

def Register(request):
    if request.method == 'GET':
       return render(request, 'Register.html', {})

def RegisterAction(request):
    if request.method == 'POST':
        global userList
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        phone = request.POST.get('t3', False)
        utype = request.POST.get('t4', False)
        status = "none"
        for i in range(len(userList)):
            user = userList[i]
            if username == user[0]:
                status = "exists"
                break
        if status == "none":
            msg = contract.functions.createUser(username, password, phone, utype).transact()
            tx_receipt = web3.eth.waitForTransactionReceipt(msg)
            userList.append([username, password, phone, utype])
            context= {'data':'New User Details Added to Blockchain with below verification hashcode & transaction details <br/>'+str(tx_receipt)}
            return render(request, 'Register.html', context)
        else:
            context= {'data':'Given username already exists'}
            return render(request, 'Register.html', context)    

def UserLoginAction(request):
    if request.method == 'POST':
        global username, contract, userList
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        utype = request.POST.get('t3', False)
        status = "UserLogin.html"
        output = 'Invalid login details'
        print(userList)
        for i in range(len(userList)):
            ulist = userList[i]
            user1 = ulist[0]
            pass1 = ulist[1]
            if user1 == username and pass1 == password and utype == ulist[3] and utype == "Donor":
                status = "DonorScreen.html"
                output = 'Welcome '+username
                break
            elif user1 == username and pass1 == password and utype == ulist[3] and utype == "Survivor":
                status = "UserScreen.html"
                output = 'Welcome '+username
                break
            elif user1 == username and pass1 == password and utype == ulist[3] and (utype == "Volunteer" or utype == "Manager" or utype == "Supervisor"):
                status = "EmployeeScreen.html"
                output = 'Welcome '+username
                break
        context= {'data':output}
        return render(request, status, context)

def AdminLoginAction(request):
    if request.method == 'POST':
        global username, contract, mdaList
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        status = "AdminLogin.html"
        output = 'Invalid login details'
        if username == "admin" and password == "admin":
            status = "AdminScreen.html"
            output = 'Welcome '+username
        context= {'data':output}
        return render(request, status, context)





