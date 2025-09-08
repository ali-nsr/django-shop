from django.core.cache import cache

from .models import Category


def build_category_tree():
    rows = list(
        Category.objects.filter(is_active=True)
        .values('id', 'title', 'slug', 'parent_id', 'position', 'icon', 'image')
        .order_by('position', 'id')
    )

    nodes = {}
    roots = []
    for r in rows:
        r['children'] = []
        nodes[r['id']] = r

    for r in rows:
        pid = r['parent_id']
        if pid:
            nodes[pid]['children'].append(r)
        else:
            roots.append(r)

    for n in nodes.values():
        n['children'].sort(key=lambda x: ((x['position'] or 0), x['id']))
    roots.sort(key=lambda x: ((x['position'] or 0), x['id']))

    return roots


def categories(request):
    cache_key = 'header_categories_tree_v1'
    categories_tree = cache.get(cache_key)
    if categories_tree is None:
        categories_tree = build_category_tree()
        cache.set(cache_key, categories_tree, 172800)  # 8 ساعت
    return {'categories': categories_tree}
