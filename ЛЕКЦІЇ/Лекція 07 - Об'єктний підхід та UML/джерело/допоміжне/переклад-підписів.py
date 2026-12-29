"""Замінює англійські підписи у вихідних SVG українськими, по порядку. Результат: тека «готові»."""
import re,sys,os
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs("готові",exist_ok=True)
def go(src,dst,L):
    t=open(src,encoding='utf-8').read(); i=t.index('<svg'); h,t=t[:i],t[i:]; L=list(L); miss=[]
    def f(m):
        s=m.group(1).strip()
        if L and s==L[0][0]: a=L.pop(0); return '>'+a[1]+'<'
        return m.group(0)
    t=re.sub(r'>([^<>]*[A-Za-z][^<>]*)<',f,t); open(dst,'w',encoding='utf-8').write(h+t); print(src,'left',L[:2])
D='Diagram'
go('вихідні-svg/дерево-діаграм.svg','готові/дерево-діаграм.svg',[(D,'Діаграма'),('Class','Діаграма'),(D,'класів'),('Component','Діаграма'),(D,'компонентів'),('Object','Діаграма'),(D,"об'єктів"),('Activity','Діаграма'),(D,'діяльності'),('Use Case','Варіанти'),(D,'використання'),('Profile','Діаграма'),(D,'профілю'),('Composite','Композитна'),('Structure','структура'),(D,' '),('Deployment','Діаграма'),(D,'розгортання'),('Package','Діаграма'),(D,'пакетів'),('Interaction','Діаграма'),(D,'взаємодії'),('State','Діаграма'),('Machine','станів'),(D,' '),('Sequence','Діаграма'),(D,'послідовності'),('Communication','Діаграма'),(D,'комунікації'),('Interaction','Огляд'),('Overview','взаємодії'),(D,' '),('Timing','Часова'),(D,'діаграма'),('Notation: UML','Нотація: UML'),('Behaviour','Діаграма'),(D,'поведінки'),('Structure','Діаграма'),(D,'структури')])
go('вихідні-svg/діяльність.svg','готові/діяльність.svg',[('Conducting','Мозковий штурм'),('[else]','[інакше]'),('[inexperienced participants in the group]','[є новачки в групі]'),('[idea(s) available]','[ідеї є]'),('[no idea(s)]','[ідей немає]'),('[more]','[кілька]'),('[one]','[одна]'),('[no time left]','[час минув]'),('[time left]','[час є]'),('[more]','[кілька]'),('[one]','[одна]'),('[none]','[жодної]'),('[no time left]','[час минув]'),('[time left]','[час є]'),('Warm-up practice','Розминка'),('Explain problem','Пояснити задачу'),('Present rules','Нагадати правила'),('Call for ideas','Просити ідеї'),('Suggest lead','Дати підказку'),('Participants write down their idea','Учасники записують свої ідеї'),('Everybody presents their idea in turn','Кожен по черзі подає ідею'),('Record idea','Записати ідею'),('Present idea','Подати ідею'),('Elaborate on idea','Розвинути ідею'),('Select most associated idea','Обрати найближчу ідею'),('Others write down their idea','Інші записують ідеї'),('Wrap up','Підсумувати')])

