def comparison(application, analyses):
    """Latest completed applicable snapshot; failed attempts do not erase history."""
    for analysis in analyses:
        if (analysis.status == 'complete' and analysis.result
                and analysis.jd_snapshot.get('version') == application.job.version
                and analysis.cv_snapshot.get('version') == application.resume_snapshot.get('version')):
            score = analysis.result['score']
            return {**score, 'state': 'Đủ dữ liệu' if score['total'] is not None else 'Chưa đủ dữ liệu', 'analysis_id': analysis.id}
    return {'total': None, 'state': 'Lỗi thời / cần đánh giá lại' if any(a.status == 'complete' for a in analyses) else ('Chưa có kết quả hợp lệ' if analyses else 'Chưa phân tích')}
