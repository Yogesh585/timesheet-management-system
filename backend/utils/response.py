from flask import jsonify


def success_response(data=None, message="Success", status_code=200):
    response = {
        "status": "success",
        "message": message
    }
    if data is not None:
        response["data"] = data
    return jsonify(response), status_code


def error_response(message="An error occurred", status_code=400):
    return jsonify({
        "status": "error",
        "message": message
    }), status_code


def paginated_response(query, page=1, per_page=10):
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    items = [item.to_dict() for item in pagination.items]

    return {
        "items": items,
        "pagination": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev
        }
    }
