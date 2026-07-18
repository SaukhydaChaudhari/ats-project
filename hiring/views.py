from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Job, Candidate, Application

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Job, Candidate, Application


# ── LOGIN ─────────────────────────────────────────────────────────
def login_view(request):
    if request.user.is_authenticated:
        return redirect('/')
    
    error = ''
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('/')
        else:
            error = 'Invalid username or password'
    
    return render(request, 'login.html', {'error': error})


# ── LOGOUT ────────────────────────────────────────────────────────
def logout_view(request):
    logout(request)
    return redirect('/login/')


# ── DASHBOARD ─────────────────────────────────────────────────────
@login_required(login_url='/login/')
def dashboard(request):
    return render(request, 'dashboard.html', {'user': request.user})


# ── JOBS ──────────────────────────────────────────────────────────
@login_required(login_url='/login/')
@api_view(['GET'])
def get_jobs(request):
    jobs = list(Job.objects.values('id', 'title', 'company', 'location'))
    return Response(jobs)


@login_required(login_url='/login/')
@csrf_exempt
@api_view(['POST'])
def add_job(request):
    title    = request.data.get('title', '').strip()
    company  = request.data.get('company', '').strip()
    location = request.data.get('location', '').strip()
    if not title or not company or not location:
        return Response({'error': 'All fields required'}, status=400)
    job = Job.objects.create(title=title, company=company, location=location)
    return Response({'id': job.id, 'title': job.title, 'company': job.company, 'location': job.location})


@login_required(login_url='/login/')
@csrf_exempt
@api_view(['DELETE'])
def delete_job(request, job_id):
    try:
        Job.objects.get(id=job_id).delete()
        return Response({'msg': 'Deleted'})
    except Job.DoesNotExist:
        return Response({'error': 'Not found'}, status=404)


# ── CANDIDATES ────────────────────────────────────────────────────
@login_required(login_url='/login/')
@api_view(['GET'])
def get_candidates(request):
    return Response(list(Candidate.objects.values('id', 'name', 'email')))


@login_required(login_url='/login/')
@csrf_exempt
@api_view(['POST'])
def add_candidate(request):
    name  = request.data.get('name', '').strip()
    email = request.data.get('email', '').strip()
    if not name or not email:
        return Response({'error': 'All fields required'}, status=400)
    if Candidate.objects.filter(email=email).exists():
        return Response({'error': 'Email already exists'}, status=400)
    c = Candidate.objects.create(name=name, email=email)
    return Response({'id': c.id, 'name': c.name, 'email': c.email})


@login_required(login_url='/login/')
@csrf_exempt
@api_view(['DELETE'])
def delete_candidate(request, candidate_id):
    try:
        Candidate.objects.get(id=candidate_id).delete()
        return Response({'msg': 'Deleted'})
    except Candidate.DoesNotExist:
        return Response({'error': 'Not found'}, status=404)


# ── APPLICATIONS ──────────────────────────────────────────────────
@login_required(login_url='/login/')
@api_view(['GET'])
def get_applications(request):
    apps = Application.objects.select_related('candidate', 'job').all()
    data = []
    for a in apps:
        data.append({
            'id':              a.id,
            'candidate_id':    a.candidate.id,
            'candidate_name':  a.candidate.name,
            'candidate_email': a.candidate.email,
            'job_id':          a.job.id,
            'job_title':       a.job.title,
            'job_company':     a.job.company,
            'status':          a.status,
        })
    return Response(data)


@login_required(login_url='/login/')
@csrf_exempt
@api_view(['POST'])
def add_application(request):
    candidate_id = request.data.get('candidate_id')
    job_id       = request.data.get('job_id')
    status       = request.data.get('status', 'applied')
    if not candidate_id or not job_id:
        return Response({'error': 'candidate_id and job_id required'}, status=400)
    try:
        candidate = Candidate.objects.get(id=candidate_id)
        job       = Job.objects.get(id=job_id)
    except Candidate.DoesNotExist:
        return Response({'error': 'Candidate not found'}, status=404)
    except Job.DoesNotExist:
        return Response({'error': 'Job not found'}, status=404)
    if Application.objects.filter(candidate=candidate, job=job).exists():
        return Response({'error': 'Already applied'}, status=400)
    a = Application.objects.create(candidate=candidate, job=job, status=status)
    return Response({
        'id':             a.id,
        'candidate_id':   a.candidate.id,
        'candidate_name': a.candidate.name,
        'job_id':         a.job.id,
        'job_title':      a.job.title,
        'job_company':    a.job.company,
        'status':         a.status,
    })


@login_required(login_url='/login/')
@csrf_exempt
@api_view(['POST'])
def update_application_status(request, app_id):
    new_status = request.data.get('status', '').strip()
    valid = ['applied', 'screening', 'interview', 'offer', 'hired', 'rejected']
    if new_status not in valid:
        return Response({'error': 'Invalid status'}, status=400)
    try:
        a = Application.objects.get(id=app_id)
        a.status = new_status
        a.save()
        return Response({'id': a.id, 'status': a.status})
    except Application.DoesNotExist:
        return Response({'error': 'Not found'}, status=404)


@login_required(login_url='/login/')
@csrf_exempt
@api_view(['DELETE'])
def delete_application(request, app_id):
    try:
        Application.objects.get(id=app_id).delete()
        return Response({'msg': 'Deleted'})
    except Application.DoesNotExist:
        return Response({'error': 'Not found'}, status=404)


# ── ANALYTICS ─────────────────────────────────────────────────────
@login_required(login_url='/login/')
@api_view(['GET'])
def analytics(request):
    status_counts = {}
    for a in Application.objects.all():
        status_counts[a.status] = status_counts.get(a.status, 0) + 1
    return Response({
        'jobs':          Job.objects.count(),
        'candidates':    Candidate.objects.count(),
        'applications':  Application.objects.count(),
        'status_counts': status_counts,
    })


def dashboard(request):
    return render(request, 'dashboard.html')




# ── JOBS ──────────────────────────────────────────────────────────
@api_view(['GET'])
def get_jobs(request):
    jobs = list(Job.objects.values('id', 'title', 'company', 'location'))
    return Response(jobs)


@csrf_exempt
@api_view(['POST'])
def add_job(request):
    title    = request.data.get('title', '').strip()
    company  = request.data.get('company', '').strip()
    location = request.data.get('location', '').strip()
    if not title or not company or not location:
        return Response({'error': 'All fields required'}, status=400)
    job = Job.objects.create(title=title, company=company, location=location)
    return Response({'id': job.id, 'title': job.title, 'company': job.company, 'location': job.location})


@csrf_exempt
@api_view(['DELETE'])
def delete_job(request, job_id):
    try:
        Job.objects.get(id=job_id).delete()
        return Response({'msg': 'Deleted'})
    except Job.DoesNotExist:
        return Response({'error': 'Not found'}, status=404)


# ── CANDIDATES ────────────────────────────────────────────────────
@api_view(['GET'])
def get_candidates(request):
    return Response(list(Candidate.objects.values('id', 'name', 'email')))


@csrf_exempt
@api_view(['POST'])
def add_candidate(request):
    name  = request.data.get('name', '').strip()
    email = request.data.get('email', '').strip()
    if not name or not email:
        return Response({'error': 'All fields required'}, status=400)
    if Candidate.objects.filter(email=email).exists():
        return Response({'error': 'Email already exists'}, status=400)
    c = Candidate.objects.create(name=name, email=email)
    return Response({'id': c.id, 'name': c.name, 'email': c.email})


@csrf_exempt
@api_view(['DELETE'])
def delete_candidate(request, candidate_id):
    try:
        Candidate.objects.get(id=candidate_id).delete()
        return Response({'msg': 'Deleted'})
    except Candidate.DoesNotExist:
        return Response({'error': 'Not found'}, status=404)


# ── APPLICATIONS ──────────────────────────────────────────────────
@api_view(['GET'])
def get_applications(request):
    apps = Application.objects.select_related('candidate', 'job').all()
    data = []
    for a in apps:
        data.append({
            'id':              a.id,
            'candidate_id':    a.candidate.id,
            'candidate_name':  a.candidate.name,
            'candidate_email': a.candidate.email,
            'job_id':          a.job.id,
            'job_title':       a.job.title,
            'job_company':     a.job.company,
            'status':          a.status,
        })
    return Response(data)


@csrf_exempt
@api_view(['POST'])
def add_application(request):
    candidate_id = request.data.get('candidate_id')
    job_id       = request.data.get('job_id')
    status       = request.data.get('status', 'applied')
    if not candidate_id or not job_id:
        return Response({'error': 'candidate_id and job_id required'}, status=400)
    try:
        candidate = Candidate.objects.get(id=candidate_id)
        job       = Job.objects.get(id=job_id)
    except Candidate.DoesNotExist:
        return Response({'error': 'Candidate not found'}, status=404)
    except Job.DoesNotExist:
        return Response({'error': 'Job not found'}, status=404)
    if Application.objects.filter(candidate=candidate, job=job).exists():
        return Response({'error': 'Already applied'}, status=400)
    a = Application.objects.create(candidate=candidate, job=job, status=status)
    return Response({
        'id':             a.id,
        'candidate_id':   a.candidate.id,
        'candidate_name': a.candidate.name,
        'job_id':         a.job.id,
        'job_title':      a.job.title,
        'job_company':    a.job.company,
        'status':         a.status,
    })


@csrf_exempt
@api_view(['POST'])
def update_application_status(request, app_id):
    new_status = request.data.get('status', '').strip()
    valid = ['applied', 'screening', 'interview', 'offer', 'hired', 'rejected']
    if new_status not in valid:
        return Response({'error': 'Invalid status'}, status=400)
    try:
        a = Application.objects.get(id=app_id)
        a.status = new_status
        a.save()
        return Response({'id': a.id, 'status': a.status})
    except Application.DoesNotExist:
        return Response({'error': 'Not found'}, status=404)


@csrf_exempt
@api_view(['DELETE'])
def delete_application(request, app_id):
    try:
        Application.objects.get(id=app_id).delete()
        return Response({'msg': 'Deleted'})
    except Application.DoesNotExist:
        return Response({'error': 'Not found'}, status=404)


# ── ANALYTICS ─────────────────────────────────────────────────────
@api_view(['GET'])
def analytics(request):
    status_counts = {}
    for a in Application.objects.all():
        status_counts[a.status] = status_counts.get(a.status, 0) + 1
    return Response({
        'jobs':          Job.objects.count(),
        'candidates':    Candidate.objects.count(),
        'applications':  Application.objects.count(),
        'status_counts': status_counts,
    })