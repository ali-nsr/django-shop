$("#id_province").change(function () {
    const url = $("order-form").attr("data-cities-url");
    const provinceId = $(this).val();

    $.ajax({
        url: '{% url "order:load_cities" %}',
        data: {
            'province_id': provinceId
        },
        success: function (data) {
            $("#id_city").html(data);
        },
        error: function (error_data) {
            console.log("error")
            console.log(error_data)
        }
    })
})
