--
-- PostgreSQL database dump
--

\restrict BXHf22cTECyTNTQpbAChC2Zgdg1MoJcZaIK0ZrI6bBuzDEgngj60JNy6lGLXESs

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: categories; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.categories (
    id integer NOT NULL,
    name character varying(50) NOT NULL
);


ALTER TABLE public.categories OWNER TO postgres;

--
-- Name: categories_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.categories_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.categories_id_seq OWNER TO postgres;

--
-- Name: categories_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.categories_id_seq OWNED BY public.categories.id;


--
-- Name: complaints; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.complaints (
    id integer NOT NULL,
    student_id integer NOT NULL,
    category_id integer NOT NULL,
    title character varying(200) NOT NULL,
    location character varying(200) NOT NULL,
    description text NOT NULL,
    priority character varying(10) NOT NULL,
    status character varying(20) DEFAULT 'Pending'::character varying NOT NULL,
    admin_remarks text DEFAULT ''::text,
    created_at timestamp without time zone DEFAULT now() NOT NULL,
    updated_at timestamp without time zone DEFAULT now() NOT NULL,
    CONSTRAINT complaints_priority_check CHECK (((priority)::text = ANY ((ARRAY['Low'::character varying, 'Medium'::character varying, 'High'::character varying, 'Urgent'::character varying])::text[]))),
    CONSTRAINT complaints_status_check CHECK (((status)::text = ANY ((ARRAY['Pending'::character varying, 'In Progress'::character varying, 'Resolved'::character varying, 'Rejected'::character varying])::text[])))
);


ALTER TABLE public.complaints OWNER TO postgres;

--
-- Name: complaints_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.complaints_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.complaints_id_seq OWNER TO postgres;

--
-- Name: complaints_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.complaints_id_seq OWNED BY public.complaints.id;


--
-- Name: status_updates; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.status_updates (
    id integer NOT NULL,
    complaint_id integer NOT NULL,
    updated_by integer NOT NULL,
    old_status character varying(20),
    new_status character varying(20) NOT NULL,
    remarks text DEFAULT ''::text,
    updated_at timestamp without time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.status_updates OWNER TO postgres;

--
-- Name: status_updates_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.status_updates_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.status_updates_id_seq OWNER TO postgres;

--
-- Name: status_updates_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.status_updates_id_seq OWNED BY public.status_updates.id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.users (
    id integer NOT NULL,
    name character varying(100) NOT NULL,
    email character varying(150) NOT NULL,
    password character varying(100) NOT NULL,
    role character varying(20) NOT NULL,
    CONSTRAINT users_role_check CHECK (((role)::text = ANY ((ARRAY['Student'::character varying, 'Administrator'::character varying])::text[])))
);


ALTER TABLE public.users OWNER TO postgres;

--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.users_id_seq OWNER TO postgres;

--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: categories id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.categories ALTER COLUMN id SET DEFAULT nextval('public.categories_id_seq'::regclass);


--
-- Name: complaints id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.complaints ALTER COLUMN id SET DEFAULT nextval('public.complaints_id_seq'::regclass);


--
-- Name: status_updates id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.status_updates ALTER COLUMN id SET DEFAULT nextval('public.status_updates_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Data for Name: categories; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.categories (id, name) FROM stdin;
1	Classroom
2	Laboratory
3	Furniture
4	Electricity
5	Internet
6	Other
\.


--
-- Data for Name: complaints; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.complaints (id, student_id, category_id, title, location, description, priority, status, admin_remarks, created_at, updated_at) FROM stdin;
1	1	1	Projector not working	Block A, Room 204	Projector powers on but shows no display during lectures.	High	Pending		2026-12-24 05:44:15.574983	2026-12-24 05:44:15.574983
2	1	5	Wi-Fi disconnects repeatedly	Library, Ground Floor	Campus Wi-Fi disconnects every few minutes.	Medium	In Progress	Network team informed.	2026-12-24 05:44:15.574983	2026-12-24 05:44:15.574983
3	3	3	Broken chairs in lab	Computer Lab 2	Three chairs have broken back supports.	Low	Resolved	Chairs replaced.	2026-12-24 05:44:15.574983	2026-12-24 05:44:15.574983
4	3	4	Fan making loud noise	Block B, Room 110	Ceiling fan vibrates and makes a loud noise.	Medium	Pending		2026-12-24 05:44:15.574983	2026-12-24 05:44:15.574983
5	1	2	PC not booting	Computer Lab 1, PC 14	Computer stops at the startup screen.	Urgent	In Progress	Technician assigned.	2026-12-24 05:44:15.574983	2026-12-24 05:44:15.574983
6	3	6	Water cooler empty	Block A, Corridor	Drinking water cooler has been empty since morning.	Low	Rejected	Duplicate of an earlier complaint.	2026-12-24 05:44:15.574983	2026-12-24 05:44:15.574983
\.


--
-- Data for Name: status_updates; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.status_updates (id, complaint_id, updated_by, old_status, new_status, remarks, updated_at) FROM stdin;
1	1	2	\N	Pending		2026-12-24 05:44:15.574983
2	2	2	\N	In Progress	Network team informed.	2026-12-24 05:44:15.574983
3	3	2	\N	Resolved	Chairs replaced.	2026-12-24 05:44:15.574983
4	4	2	\N	Pending		2026-12-24 05:44:15.574983
5	5	2	\N	In Progress	Technician assigned.	2026-12-24 05:44:15.574983
6	6	2	\N	Rejected	Duplicate of an earlier complaint.	2026-12-24 05:44:15.574983
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.users (id, name, email, password, role) FROM stdin;
1	Mamoona Azam	student@campus.edu	student123	Student
2	Campus Administrator	admin@campus.edu	admin123	Administrator
3	Ali Raza	ali@campus.edu	student123	Student
\.


--
-- Name: categories_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.categories_id_seq', 6, true);


--
-- Name: complaints_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.complaints_id_seq', 6, true);


--
-- Name: status_updates_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.status_updates_id_seq', 6, true);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.users_id_seq', 3, true);


--
-- Name: categories categories_name_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.categories
    ADD CONSTRAINT categories_name_key UNIQUE (name);


--
-- Name: categories categories_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.categories
    ADD CONSTRAINT categories_pkey PRIMARY KEY (id);


--
-- Name: complaints complaints_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.complaints
    ADD CONSTRAINT complaints_pkey PRIMARY KEY (id);


--
-- Name: status_updates status_updates_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.status_updates
    ADD CONSTRAINT status_updates_pkey PRIMARY KEY (id);


--
-- Name: users users_email_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_email_key UNIQUE (email);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: complaints complaints_category_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.complaints
    ADD CONSTRAINT complaints_category_id_fkey FOREIGN KEY (category_id) REFERENCES public.categories(id);


--
-- Name: complaints complaints_student_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.complaints
    ADD CONSTRAINT complaints_student_id_fkey FOREIGN KEY (student_id) REFERENCES public.users(id);


--
-- Name: status_updates status_updates_complaint_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.status_updates
    ADD CONSTRAINT status_updates_complaint_id_fkey FOREIGN KEY (complaint_id) REFERENCES public.complaints(id);


--
-- Name: status_updates status_updates_updated_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.status_updates
    ADD CONSTRAINT status_updates_updated_by_fkey FOREIGN KEY (updated_by) REFERENCES public.users(id);


--
-- PostgreSQL database dump complete
--

\unrestrict BXHf22cTECyTNTQpbAChC2Zgdg1MoJcZaIK0ZrI6bBuzDEgngj60JNy6lGLXESs

