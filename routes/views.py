import heapq
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import AirportNode, Route
from .forms import RouteForm, NthNodeForm, ShortestRouteForm

def index(request):
    add_route_form = RouteForm()
    nth_node_form = NthNodeForm()
    shortest_route_form = ShortestRouteForm()
    
    context = {
        'add_route_form': add_route_form,
        'nth_node_form': nth_node_form,
        'shortest_route_form': shortest_route_form,
        'routes': Route.objects.all(),
        'airports': AirportNode.objects.all(),
    }
    
    return render(request, 'routes/index.html', context)

def add_route(request):
    if request.method == 'POST':
        form = RouteForm(request.POST)
        if form.is_valid():
            source_code = form.cleaned_data['source_code']
            dest_code = form.cleaned_data['destination_code']
            position = form.cleaned_data['position']
            duration = form.cleaned_data['duration']
            
            source, _ = AirportNode.objects.get_or_create(code=source_code)
            dest, _ = AirportNode.objects.get_or_create(code=dest_code)
            
            Route.objects.create(
                source=source,
                destination=dest,
                position=position,
                duration=duration
            )
            messages.success(request, f"Successfully added route {source.code} -({position})-> {dest.code}.")
        else:
            for error in form.errors.values():
                messages.error(request, error)
    return redirect('index')

def find_nth_node(request):
    if request.method == 'POST':
        form = NthNodeForm(request.POST)
        if form.is_valid():
            root_code = form.cleaned_data['root_node']
            direction = form.cleaned_data['direction']
            n = form.cleaned_data['n']
            
            try:
                current = AirportNode.objects.get(code=root_code)
                path = [current.code]
                for _ in range(n):
                    route = Route.objects.filter(source=current, position=direction).first()
                    if not route:
                        current = None
                        break
                    current = route.destination
                    path.append(current.code)
                    
                if current:
                    messages.info(request, f"Question 1 Result: The {n}th {direction} node from {root_code} is {current.code}. Path: {' -> '.join(path)}")
                else:
                    messages.warning(request, f"Question 1 Result: Cannot go {n} steps {direction} from {root_code}. Reached end of path.")
            except AirportNode.DoesNotExist:
                messages.error(request, f"Airport {root_code} does not exist.")
    return redirect('index')

def find_longest_node(request):
    roots = AirportNode.objects.filter(incoming_routes__isnull=True)
    if not roots:
        roots = AirportNode.objects.all()
        
    if not roots:
        messages.warning(request, "No airports in the database.")
        return redirect('index')
        
    max_duration = -1
    longest_node = None
    best_path = []
    
    for root in roots:
        stack = [(root, 0, [root.code])]
        while stack:
            node, curr_dur, path = stack.pop()
            
            if curr_dur > max_duration:
                max_duration = curr_dur
                longest_node = node
                best_path = path
                
            for route in node.outgoing_routes.all():
                stack.append((route.destination, curr_dur + route.duration, path + [route.destination.code]))
                
    if longest_node is not None:
        messages.info(request, f"Question 2 Result: Longest Node is {longest_node.code} with duration {max_duration}. Route: {' -> '.join(best_path)}")
    return redirect('index')

def find_shortest_route(request):
    if request.method == 'POST':
        form = ShortestRouteForm(request.POST)
        if form.is_valid():
            code1 = form.cleaned_data['airport1_code']
            code2 = form.cleaned_data['airport2_code']
            
            try:
                node1 = AirportNode.objects.get(code=code1)
                node2 = AirportNode.objects.get(code=code2)
            except AirportNode.DoesNotExist:
                messages.error(request, "One or both airports do not exist.")
                return redirect('index')
                
            def get_duration_from_root(node):
                duration = 0
                path = [node.code]
                current = node
                while True:
                    incoming = current.incoming_routes.first()
                    if not incoming:
                        break
                    duration += incoming.duration
                    current = incoming.source
                    path.insert(0, current.code)
                return duration, path

            dur1, path1 = get_duration_from_root(node1)
            dur2, path2 = get_duration_from_root(node2)
            
            if dur1 < dur2:
                messages.info(request, f"Question 3 Result: {code1} is shorter ({dur1} duration) than {code2} ({dur2} duration). Path to {code1}: {' -> '.join(path1)}")
            elif dur2 < dur1:
                messages.info(request, f"Question 3 Result: {code2} is shorter ({dur2} duration) than {code1} ({dur1} duration). Path to {code2}: {' -> '.join(path2)}")
            else:
                messages.info(request, f"Question 3 Result: Both {code1} and {code2} have the same duration ({dur1}) from the root.")
                
    return redirect('index')
