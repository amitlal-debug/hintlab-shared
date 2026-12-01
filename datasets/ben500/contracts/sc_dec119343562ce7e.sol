contract AccessAdmin {
    uint64 public discountEndTime = 0;

     
    function _buyDiscountTTM(uint256 _paymentAmount) private {
        if (block.timestamp <= discountEndTime) {
            require(_paymentAmount == 0.64 ether, "Incorrect payment amount for discount period");
        } else {
            require(_paymentAmount == 0.99 ether, "Incorrect payment amount for regular period");
        }
    }
}