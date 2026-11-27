import type { Seller } from "../types/api";
import { fmtPhone } from "../utils/format";
import { SELLER_SHORT } from "../utils/labels";
import { Icon } from "./Icon";

const HIDDEN_NOTE = "Источник показывает номер только по кнопке «Показать номер». Qonys не обходит это ограничение.";

/** Phone line directly under the photo. Only numbers that the source/feed publishes openly are shown. */
export function SellerStrip({ seller, className = "seller-strip" }: { seller: Seller; className?: string }) {
  return (
    <div className={className}>
      {seller.phone ? (
        <a className="phone-link" href={`tel:${seller.phone}`}><Icon name="phone" />{fmtPhone(seller.phone)}</a>
      ) : (
        <span className="phone-link phone-link--na" title={seller.phone_policy === "hidden_by_source" ? HIDDEN_NOTE : undefined}>
          <Icon name="phone" />Номер не указан
        </span>
      )}
      {seller.type && <span className="seller-type">{SELLER_SHORT[seller.type] ?? seller.type}</span>}
    </div>
  );
}
