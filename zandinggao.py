
import streamlit as st
import pandas as pd
import json
import os
import hashlib

if __name__ == '__main__':
    st.set_page_config(
        page_title="清华大学新生入学一站通",
        page_icon="",
        layout="wide",
    )
    col1, col2 = st.columns([13,6])
    col1.markdown('<h1 style="color: #5c307d;">清华大学新生入学一站通</h1>', unsafe_allow_html=True) # 大标题
    col2.image("OIP-C.jpg", width=200) # 右侧放清华大学校徽
    st.markdown("清华给的那个小册子太不方便了，我尝试把它搬到了这个网站")#吐槽
    # 用户名 + 密码 输入（用于区分不同用户的完成情况）
    username = st.text_input("用户名（用于保存进度）", value=st.session_state.get('current_user', ''))
    password = st.text_input("密码", type='password')
    col_login1, col_login2 = st.columns([1,1])
    if col_login1.button("登录"):
        st.session_state['attempt_login'] = True
    if col_login2.button("注册/设置密码"):
        st.session_state['attempt_register'] = True
    st.session_state['current_user'] = username

    tab_richeng, tab_wenda, tab_ad , tab_achivement= st.tabs(["日程安排","校园常见问题", "社团广告","成就"])

# ---- 用户数据加载/保存（文件：user_data.json） ----
USER_DATA_FILE = os.path.join(os.path.dirname(__file__), 'user_data.json') if '__file__' in globals() else 'user_data.json'

def load_all_user_data():
    if os.path.exists(USER_DATA_FILE):
        try:
            with open(USER_DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_all_user_data(data):
    try:
        with open(USER_DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def load_user_state(user):
    all_data = load_all_user_data()
    user_data = all_data.get(user, {})
    # restore achievements and checkpoint1 if present
    if 'achievements' in user_data:
        st.session_state['achievements'] = user_data['achievements']
    if 'checkpoint1' in user_data:
        st.session_state['checkpoint1'] = user_data['checkpoint1']
    if 'checkpoint2' in user_data:
        st.session_state['checkpoint2'] = user_data['checkpoint2']
    # restore checkbox keys
    for k, v in user_data.get('keys', {}).items():
        st.session_state[k] = v

def hash_password(pw: str) -> str:
    return hashlib.sha256(pw.encode('utf-8')).hexdigest()

def save_user_state(user):
    if not user:
        return
    all_data = load_all_user_data()
    # preserve any existing user metadata (like password_hash) by merging
    existing = all_data.get(user, {})
    keys_to_save = {}
    for k in list(st.session_state.keys()):
        if k.startswith('start_row1_') or k.startswith('start_row2_') or k.startswith('finish_row1_') or k.startswith('finish_row2_'):
            keys_to_save[k] = st.session_state.get(k)
    # build new user entry by starting from existing and updating fields we manage
    user_entry = dict(existing)  # shallow copy
    user_entry['keys'] = keys_to_save
    user_entry['achievements'] = st.session_state.get('achievements', existing.get('achievements', []))
    user_entry['checkpoint1'] = st.session_state.get('checkpoint1', existing.get('checkpoint1', False))
    user_entry['checkpoint2'] = st.session_state.get('checkpoint2', existing.get('checkpoint2', False))

    all_data[user] = user_entry
    save_all_user_data(all_data)

# 在首次加载页面时，根据用户操作处理登录或注册（处理放在 user 函数定义之后）
if username:
    # 处理注册
    if st.session_state.get('attempt_register'):
        if not password:
            st.error('请输入密码以完成注册')
        else:
            all_data = load_all_user_data()
            entry = all_data.get(username, {})
            entry.setdefault('keys', {})
            entry['password_hash'] = hash_password(password)
            entry['achievements'] = entry.get('achievements', [])
            entry['checkpoint1'] = entry.get('checkpoint1', False)
            all_data[username] = entry
            save_all_user_data(all_data)
            st.success('注册成功并已登录')
            st.session_state['logged_in'] = True
            load_user_state(username)
            st.session_state.pop('attempt_register', None)
    # 处理登录
    if st.session_state.get('attempt_login'):
        all_data = load_all_user_data()
        entry = all_data.get(username)
        if not entry :
            st.error('用户不存在或未注册，请先注册')
        else:
            if not password:
                st.error('请输入密码')
            elif hash_password(password) == entry.get('password_hash'):
                st.success('登录成功')
                st.session_state['logged_in'] = True
                load_user_state(username)
            else:
                st.error('密码错误')
        st.session_state.pop('attempt_login', None)

    # 如果尚未登录，则停止继续渲染页面（只显示登录/注册），登录后页面将重新运行并显示完整内容
    if not st.session_state.get('logged_in'):
        st.info('请先登录或注册以查看完整页面内容')
        st.stop()

    # 如果填写了用户名但尚未加载该用户的数据，则自动加载（方便仅填写用户名的场景）
    if username and st.session_state.get('loaded_user') != username:
        try:
            load_user_state(username)
        except Exception:
            pass
        st.session_state['loaded_user'] = username

    #开始写各个tab的内容
    #先写什么时候该干什么
    with tab_richeng:
        # 生成事项列表
        import datetime
        today = datetime.date.today()
        tasks = [
            {"事项": "兵役相关", "开始日期": datetime.date(2025, 6, 30), "截止日期": datetime.date(2025, 8, 20), "网址": "https://www.gjbzb.gov.cn", "已开始": False, "已完成": False},
            {"事项": "登记住宿事项", "开始日期": datetime.date(2025, 7, 1), "截止日期": datetime.date(2025, 8, 3), "网址": "“清华家园网”公众号", "已开始": False, "已完成": False},
            {"事项": "代管院系查询", "开始日期": datetime.date(2025, 7, 5), "截止日期": datetime.date(2025, 7, 31), "网址": "http://bk.join-tsinghua.edu.cn/bz/wsbm/lqcx_login.jsp", "已开始": False, "已完成": False},
            {"事项": "未查到则网选代管院系", "开始日期": datetime.date(2025, 7, 5), "截止日期": datetime.date(2025, 7, 31), "网址": "https://wxyx.join-tsinghua.edu.cn", "已开始": False, "已完成": False},
            {"事项": "新生经济情况调查", "开始日期": datetime.date(2025, 7, 14), "截止日期": datetime.date(2025, 8, 10), "网址": "https://pre-register.tsinghua.edu.cn", "已开始": False, "已完成": False},
            {"事项": "买被子", "开始日期": datetime.date(2025, 7, 18), "截止日期": datetime.date(2025, 8, 5), "网址": "https://pre-register.tsinghua.edu.cn", "已开始": False, "已完成": False},
            {"事项": "新生骨干（劳力）报名", "开始日期": datetime.date(2025, 7, 23), "截止日期": datetime.date(2025, 8,6), "网址": "http://freshiman.student.tsinghua.edu.cn", "已开始": False, "已完成": False},
            {"事项": "奖励金申请", "开始日期": datetime.date(2025, 8, 1), "截止日期": datetime.date(2025, 9, 1), "网址": "https://admission.join-tsinghua.edu.cn", "已开始": False, "已完成": False},
            {"事项": "清小搭体验", "开始日期": datetime.date(2025, 8, 1), "截止日期": datetime.date(2025, 8, 20), "网址": "https://www.xiaoda.tsinghua.edu.cn", "已开始": False, "已完成": False},
            {"事项": "大学如何学", "开始日期": datetime.date(2025, 8, 1), "截止日期": datetime.date(2025, 9, 14), "网址": "https://www.maic.tsinghua.edu.cn", "已开始": False, "已完成": False},
            {"事项": "学生证帅照提交", "开始日期": datetime.date(2025, 8, 4), "截止日期": datetime.date(2025, 8, 14), "网址": "https://pre-register.tsinghua.edu.cn", "已开始": False, "已完成": False},
            {"事项": "行李托运", "开始日期": datetime.date(2025, 8, 15), "截止日期": datetime.date(2025, 8, 20), "网址": "", "已开始": False, "已完成": False},
            {"事项": "亲友入校报备", "开始日期": datetime.date(2025, 8, 15), "截止日期": datetime.date(2025, 8, 20), "网址": "时间网址等通知", "已开始": False, "已完成": False},
            {"事项": "报告", "开始日期": datetime.date(2025, 10, 20), "截止日期": datetime.date(2025, 11, 20), "网址": "", "已开始": False, "已完成": False}
        ]
        # 将当前处于“可做”时间区间的事项单独显示在顶部（只读，不创建重复的 widget key）
        half = (len(tasks) + 1) // 2
        active_items = [(i, t) for i, t in enumerate(tasks) if t["开始日期"] <= today <= t["截止日期"]]
        if active_items:
            st.subheader("当前可做的事项")
            for i, task in active_items:
                url = str(task.get('网址', '')).strip()
                if url:
                    st.markdown(f"<a href='{url}' target='_blank' rel='noopener noreferrer'><strong>{task['事项']}</strong></a>", unsafe_allow_html=True)
                else:
                    st.markdown(f"**{task['事项']}**")
                st.markdown(f"<span style='color:#888'>开始：{task['开始日期'].strftime('%Y-%m-%d')} &nbsp;&nbsp; 截止：{task['截止日期'].strftime('%Y-%m-%d')}</span>", unsafe_allow_html=True)
                # 读取对应的 session_state key（但不创建新的交互控件，避免重复 key）
                if i < half:
                    start_key = f"start_row1_{i}"
                    finish_key = f"finish_row1_{i}"
                else:
                    start_key = f"start_row2_{i-half}"
                    finish_key = f"finish_row2_{i-half}"
                started = st.session_state.get(start_key, False)
                finished = st.session_state.get(finish_key, False)
                if not started:
                    st.info("尚未开始")
                elif started and not finished:
                    st.warning("进行中（未完成）")
                else:
                    st.success("已完成")
        st.subheader("新生入学日程安排")
        half = (len(tasks) + 1) // 2
        row1_tasks = tasks[:half]
        row2_tasks = tasks[half:]
        # 第一行
        cols1 = st.columns(len(row1_tasks))
        for i, (col, task) in enumerate(zip(cols1, row1_tasks)):
       #url = col.text_input(f"填写网址", value=task["网址"], key=f"url_row1_{i}")
          #  btn_label = f"跳转"
          #  if col.button(btn_label, key=f"jump_row1_{i}"):
           #     if url:
               #     st.experimental_open_url(url)
               # else:
               #     st.warning("请先填写网址！")
            url = str(task.get('网址', '')).strip()
            if url:
                # 事项名称显示为可点击超链接，新的标签页打开
                col.markdown(f"<a href='{url}' target='_blank' rel='noopener noreferrer'><strong>{task['事项']}</strong></a>", unsafe_allow_html=True)
            else:
                col.markdown(f"**{task['事项']}**")
            col.markdown(f"<span style='color:#888'>开始日期：{task['开始日期'].strftime('%Y-%m-%d')}</span>", unsafe_allow_html=True)
            col.markdown(f"<span style='color:#888'>截止日期：{task['截止日期'].strftime('%Y-%m-%d')}</span>", unsafe_allow_html=True)
            can_edit = today >= task["开始日期"] and today <= task["截止日期"]
            started = col.checkbox("已开始", value=task["已开始"], key=f"start_row1_{i}", disabled=not can_edit)
            finished = col.checkbox("已完成", value=task["已完成"], key=f"finish_row1_{i}", disabled=not can_edit)
            if not can_edit:
                col.info("未到开始日期，暂不可操作")
            else:
                if (today >= task["开始日期"] and today <= task["截止日期"] and not started):
                    col.info(f"{task['事项']}已可开始！")
                days_to_deadline = (task["截止日期"] - today).days
                if (days_to_deadline <= 3 and days_to_deadline >= 0 and not finished):
                    col.warning(f"{task['事项']}即将截止，请尽快完成！")
                if started and not finished:
                    col.warning("未完成")
                elif started and finished:
                    col.success("已完成")
        # 第二行
        cols2 = st.columns(len(row2_tasks))
        for i, (col, task) in enumerate(zip(cols2, row2_tasks)):
           # url = col.text_input(f"填写网址", value=task["网址"], key=f"url_row2_{i}")
           # btn_label = f"跳转"
            #if col.button(btn_label, key=f"jump_row2_{i}"):
             #   if url:
              #      st.open_url(url)
              #  else:
               #     st.warning("请先填写网址！")
            url = str(task.get('网址', '')).strip()
            if url:
                col.markdown(f"<a href='{url}' target='_blank' rel='noopener noreferrer'><strong>{task['事项']}</strong></a>", unsafe_allow_html=True)
            else:
                col.markdown(f"**{task['事项']}**")
            col.markdown(f"<span style='color:#888'>开始日期：{task['开始日期'].strftime('%Y-%m-%d')}</span>", unsafe_allow_html=True)
            col.markdown(f"<span style='color:#888'>截止日期：{task['截止日期'].strftime('%Y-%m-%d')}</span>", unsafe_allow_html=True)
            can_edit = today >= task["开始日期"] and today <= task["截止日期"]
            started = col.checkbox("已开始", value=task["已开始"], key=f"start_row2_{i}", disabled=not can_edit)
            finished = col.checkbox("已完成", value=task["已完成"], key=f"finish_row2_{i}", disabled=not can_edit)
            if not can_edit:
                col.info("未到开始日期，暂不可操作")
            else:
                if (today >= task["开始日期"] and today <= task["截止日期"] and not started):
                    col.info(f"{task['事项']}已可开始！")
                days_to_deadline = (task["截止日期"] - today).days
                if (days_to_deadline <= 3 and days_to_deadline >= 0 and not finished):
                    col.warning(f"{task['事项']}即将截止，请尽快完成！")
                if started and not finished:
                    col.warning("未完成")
                elif started and finished:
                    col.success("已完成")
        #写一些有关提示
        st.subheader("tips(包含部分手续问题的解答)")
        st.markdown("1.记得回高中领取档案袋，不要开封。报道时带上。如果你是团员，还要记得拿组织关系证明和介绍信。如有疑问，问询你的高中班主任老师。")
        st.markdown("2.随通知书寄来的中行卡记得激活，然后存一些钱，学费住宿费在这里扣，奖学金也发到这里。")
        st.markdown("3.买被子要518元。")
        st.markdown("4.新生骨干纯苦力，不过可以提前到校。")
        st.markdown("5.奖励金申请只有领军和自强的有。")
        st.markdown("6.集体户口可转可不转，要转请咨询电话010-62793011")
        st.markdown("7.清小搭用户名为本人证件号，初始密码Thu@2025录取书后六位")
        st.markdown("8.大学如何学课程没必要完成，但完成了有惊喜，账号密码和清小搭相同")
        # （保存动作移动到脚本末尾，统一处理）

        
#再写常见问题
    with tab_wenda:
        st.header("校园常见问题")
        faq_data = [
            #后续需要根据实际修改问题
            {"问题": "清华里有哪些食堂，各有哪些优劣？", "回答": "紫荆区宿舍区有紫荆园、桃李园、芝兰园和玉树园\
             四个食堂。紫荆园大，菜品多样，三楼酸菜鱼好吃；桃李园有夜宵，面食和翘脚牛肉好吃，三楼是云南风味点餐餐厅；\
             芝兰园主包还没去过；玉树园有一点不辣的红汤火锅。沿着学堂路往前有丁香园，羊杂汤和烤肉拌饭是特色；\
             再往后是听涛园和清芬园，主包只在听涛园吃过油条豆浆，还不错；\
             清芬园负一楼有清清快餐，天椒牛肉堡是一绝，二楼烤鸭好吃，三楼和寓园一样是教师食堂，和老师关系好可以去打牙祭。\
             观畴园离西大操场不远，星空铁板烧要去尝\
             照澜园是商业区，琳琅满目；\
             荷园有豆腐很好吃，春天还有惊喜菜品；……总之清华的食堂都好吃，值得多多探索。"},
            {"问题": "怎么找到女朋友？", "回答": "主包也没找到，不过记住六字真言：“自信，主动，交流”"},
            {"问题": "校园内的运动场所有哪些？", "回答": "清华的运动场地总面积可是未名湖的七倍；\
             主要集中在南起清华路，北至紫荆宿舍，东起明德路，西至新民路的区域内。\
             西操周围有也有一点。几乎所有运动都能找到场地和搭子，注意室内场地需要预约。"},
            {"问题": "如何加入学生社团？", "回答": "百团大战有得你逛的，大多数都是扫码就进。"},
            {"问题": "自行车有必要买吗", "回答": "一天大概行程三公里，想走也行，\
             清华学生可以白嫖美团，但是高峰期可能会没有车。所以买车有必要。"},
        ]
        df_faq = pd.DataFrame(faq_data)
        df_faq.index += 1 # 常见问题的序号会从1开始而不是0
        st.table(df_faq)
        # 添加问题输入框
        user_question = st.text_input("若有没写到的问题，请标在这里，我们将尽快给出解答")
        st.button("提交问题")
        checkpoint1 = st.checkbox("检查点1")
        st.session_state['checkpoint1'] = checkpoint1
        if 'achievements' not in st.session_state:
            st.session_state['achievements'] = [
                {"成就": "现在进行时", "描述": "你已经开始进行第一个事项","完成情况":False},
                {"成就": "现在完成时", "描述": "你已经完成第一个事项", "完成情况": False},
                {"成就": "半壁江山", "描述": "你已经完成了一半事项", "完成情况": False},
                {"成就": "全部达成", "描述": "你已经完成了所有事项", "完成情况": False},
                {"成就": "好奇宝宝", "描述": "你点击了校园常见问题", "完成情况": False},
                {"成就": "优质客户", "描述": "你点击了社团广告", "完成情况": False},
            ]
        st.session_state['achievements'][4]['完成情况'] = checkpoint1
        #user_question = st.text_input("若有没写到的问题，请标在这里，我们将尽快给出解答")
        # （保存将在脚本末尾统一处理）
        
#再写社团广告
    with tab_ad:
        st.header("社团广告")
        #st.markdown("这里是社团广告的内容，该页面将会展示各个学生社团的介绍和招新信息。")
        club_data = [
            {"社团名称": "次世代动漫社", "简介": "走错人生第二步"},
            {"社团名称": "桌游社", "简介": "我们的社团正在蒸蒸日上哦"},
            {"社团名称": "金融社", "简介": "做时间的朋友"},
        ]
        cols = st.columns(len(club_data))
        for i, (col, club) in enumerate(zip(cols, club_data)):
            col.markdown(f"### {club['社团名称']}")
            col.markdown(f"{club['简介']}")
        st.markdown("-----------------------------------------------------------")
        st.markdown("ps.百团大战九月下旬举行")
        st.markdown("如果你也想宣传你的社团，可以联系我！zhangxl25@mails.tsinghua.edu.cn")
        checkpoint2 = st.checkbox("检查点2")
        st.session_state['checkpoint2'] = checkpoint2
        # 解锁第6个成就（优质客户）——用户查看了社团广告
        if 'achievements' not in st.session_state:
            st.session_state['achievements'] = [
                {"成就": "现在进行时", "描述": "你已经开始进行第一个事项","完成情况":False},
                {"成就": "现在完成时", "描述": "你已经完成第一个事项", "完成情况": False},
                {"成就": "半壁江山", "描述": "你已经完成了一半事项", "完成情况": False},
                {"成就": "全部达成", "描述": "你已经完成了所有事项", "完成情况": False},
                {"成就": "好奇宝宝", "描述": "你点击了校园常见问题", "完成情况": False},
                {"成就": "优质客户", "描述": "你点击了社团广告", "完成情况": False},
            ]
        st.session_state['achievements'][5]['完成情况'] = checkpoint2
        # （保存将在脚本末尾统一处理）


#最后写成就系统
    with tab_achivement:
        st.header("你达成的成就")
        # 初始化或读取现有成就
        if 'achievements' not in st.session_state:
            st.session_state['achievements'] = [
                {"成就": "现在进行时", "描述": "你已经开始进行第一个事项","完成情况":False},
                {"成就": "现在完成时", "描述": "你已经完成第一个事项", "完成情况": False},
                {"成就": "半壁江山", "描述": "你已经完成了一半事项", "完成情况": False},
                {"成就": "全部达成", "描述": "你已经完成了所有事项", "完成情况": False},
                {"成就": "好奇宝宝", "描述": "你点击了校园常见问题", "完成情况": False},
                {"成就": "优质客户", "描述": "你点击了社团广告", "完成情况": False},
            ]
        Achivment = st.session_state['achievements']
        # 更新成就状态：第一个成就（开始）
        started_any = any(st.session_state.get(k, False) for k in st.session_state if k.startswith('start_row1_') or k.startswith('start_row2_'))
        if started_any:
            Achivment[0]['完成情况'] = True
        # 第二个成就：任一完成则触发
        finished_any = any(st.session_state.get(k, False) for k in st.session_state if k.startswith('finish_row1_') or k.startswith('finish_row2_'))
        if finished_any:
            Achivment[1]['完成情况'] = True
        # 第三个成就：完成至少一半事项
        total = len(tasks)
        finished_count = sum(1 for k in st.session_state if (k.startswith('finish_row1_') or k.startswith('finish_row2_')) and st.session_state.get(k))
        if finished_count >= total // 2:
            Achivment[2]['完成情况'] = True
        # 第四个成就：全部完成
        if finished_count == total:
            Achivment[3]['完成情况'] = True
        # 保存回 session
        st.session_state['achievements'] = Achivment
        # 网格展示：每行3列
        cols_per_row = 3
        for i in range(0, len(Achivment), cols_per_row):
            row = Achivment[i:i+cols_per_row]
            cols = st.columns(len(row))
            for col, ach in zip(cols, row):
                if ach['完成情况']:
                    col.success(f"{ach['成就']}\n{ach['描述']}")
                else:
                    col.info(f"{ach['成就']}\n{ach['描述']}")
        # （保存将在脚本末尾统一处理）

    # 在脚本末尾统一保存当前登录用户的状态（确保 achievements/keys 同步到文件，并保留 password_hash）
    try:
        # 保存用户状态：如果填写了用户名则保存（这样切换用户名或未显式按登录也能持久化进度）
        if username:
            save_user_state(username)
    except Exception:
        pass