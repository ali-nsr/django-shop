var h_list = document.querySelectorAll("h2, h3, h4, h5, h6");
var counter = 1;
h_list.forEach(h => {
    //create id from heading text
    var id =
        h.getAttribute('id') ||
        counter++
    h.innerText
        .toLowerCase()
        .replace(/[` ~!@#$%^&*()_|+\-=?;:'",.<>\{\}\[\]\\\/]/gi, '')
        .replace(/ +/g, '-')

    //add the id to the heading
    h.setAttribute('id', id)

    //append parent class to heading
    h.classList.add('anchor-heading')

    //create an anchor
    let anchor = document.createElement('a')
    anchor.className = 'anchor-link'
    anchor.href = '#' + id

    //append anchor after heading text
    h.appendChild(anchor)
})
