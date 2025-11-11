FROM python

RUN pip install virtualenv
ENV VIRTUAL_ENV=/v_test
RUN virtualenv v_test -p python
ENV PATH="VIRTUAL_ENV/bin:$PATH"

WORKDIR /ClinicManagement
ADD . /ClinicManagement

RUN pip install -r requirements.txt

COPY . /ClinicManagement

ENV PORT 5000

CMD python ClinicManagement/ClinicManagement/src/index.py
CMD ["python3", "index.py"]