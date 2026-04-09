from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import Blog, Comment


def home(request):
    return render(request, 'index.html')


def login_user(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        print("USERNAME:", username)
        print("PASSWORD:", password)

        user = authenticate(request, username=username, password=password)

        print("USER OBJECT:", user)  # 👈 THIS IS KEY

        if user is not None:
            login(request, user)
            print("LOGIN SUCCESS")

            if user.is_staff:
                return redirect('admin_dashboard')
            else:
                return redirect('blog_list')

        else:
            print("LOGIN FAILED")
            messages.error(request, "Invalid username or password")
            return redirect('login')

    return render(request, 'auth/login.html')


def register_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        # Validation
        if not username or not email or not password1 or not password2:
            messages.error(request, "All fields are required")
            return redirect('register')

        if password1 != password2:
            messages.error(request, "Passwords do not match")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        # Create user
        User.objects.create_user(
            username=username,
            email=email,
            password=password1
        )

        messages.success(request, "User registered successfully")
        return redirect('login')

    return render(request, 'auth/register.html')



def logout_user(request):
    logout(request)
    return redirect('login')



@login_required
def add_blog(request):
    if request.method == "POST":
        title = request.POST.get('title')
        content = request.POST.get('content')

        if not title or not content:
            messages.error(request, "All fields are required")
            return redirect('add_blog')

        Blog.objects.create(
            title=title,
            content=content,
            author=request.user
        )

        messages.success(request, "Blog created successfully")
        return redirect('blog_list')  

    return render(request, 'pages/add_blog.html')



@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        messages.error(request, "Access denied")
        return redirect('blog_list')

    users = User.objects.all().order_by('-date_joined')
    blogs = Blog.objects.all().order_by('-created_at')

    return render(request, 'dashboard/admin_dashboard.html', {
        'users': users,
        'blogs': blogs
    })

@login_required
def admin_delete_user(request, id):
    if not request.user.is_staff:
        messages.error(request, "Access denied")
        return redirect('blog_list')
        
    user_to_delete = get_object_or_404(User, id=id)
    if not user_to_delete.is_superuser: # Prevent deleting superusers easily
        user_to_delete.delete()
        messages.success(request, "User deleted successfully")
    return redirect('admin_dashboard')

@login_required
def admin_view_blog(request, id):
    if not request.user.is_staff:
        messages.error(request, "Access denied")
        return redirect('blog_list')
        
    blog = get_object_or_404(Blog, id=id)
    comments = blog.comments.all().order_by('-created_at')
    return render(request, 'dashboard/admin_blog_detail.html', {'blog': blog, 'comments': comments})

@login_required
def admin_delete_blog(request, id):
    if not request.user.is_staff:
        messages.error(request, "Access denied")
        return redirect('blog_list')
        
    blog = get_object_or_404(Blog, id=id)
    blog.delete()
    messages.success(request, "Blog deleted successfully")
    return redirect('admin_dashboard')

@login_required
def admin_delete_comment(request, id):
    if not request.user.is_staff:
        messages.error(request, "Access denied")
        return redirect('blog_list')
        
    comment = get_object_or_404(Comment, id=id)
    blog_id = comment.blog.id
    comment.delete()
    messages.success(request, "Comment deleted successfully")
    return redirect('admin_view_blog', id=blog_id)


@login_required
def blog_list(request):
    blogs = Blog.objects.all().order_by('-created_at')
    return render(request, 'pages/blog_list.html', {'blogs': blogs})


@login_required
def profile(request):
    # Fetch blogs authored by the logged-in user
    blogs = Blog.objects.filter(author=request.user).order_by('-created_at')
    return render(request, 'pages/profile.html', {'blogs': blogs})

def blog_detail(request, id):
    blog = get_object_or_404(Blog, id=id)
    comments = blog.comments.all().order_by('-created_at')
    return render(request, 'pages/blog_detail.html', {'blog': blog, 'comments': comments})

@login_required
def edit_blog(request, id):
    blog = get_object_or_404(Blog, id=id)
    
    # Ensure only the author can edit
    if blog.author != request.user:
        messages.error(request, "You are not authorized to edit this blog.")
        return redirect('blog_detail', id=blog.id)
        
    if request.method == "POST":
        title = request.POST.get('title')
        content = request.POST.get('content')
        
        if not title or not content:
            messages.error(request, "All fields are required")
        else:
            blog.title = title
            blog.content = content
            blog.save()
            messages.success(request, "Blog updated successfully")
            return redirect('blog_detail', id=blog.id)
            
    return render(request, 'pages/edit_blog.html', {'blog': blog})

@login_required
def delete_blog(request, id):
    blog = get_object_or_404(Blog, id=id)
    
    if blog.author != request.user:
        messages.error(request, "You are not authorized to delete this blog.")
        return redirect('blog_detail', id=blog.id)
        
    if request.method == "POST":
        blog.delete()
        messages.success(request, "Blog deleted successfully")
        return redirect('profile')
        
    return redirect('profile')

@login_required
def add_comment(request, id):
    blog = get_object_or_404(Blog, id=id)
    
    if request.method == "POST":
        content = request.POST.get('content')
        if content:
            Comment.objects.create(
                blog=blog,
                user=request.user,
                content=content
            )
            messages.success(request, "Comment added!")
        else:
            messages.error(request, "Comment cannot be empty.")
            
    return redirect('blog_detail', id=blog.id)