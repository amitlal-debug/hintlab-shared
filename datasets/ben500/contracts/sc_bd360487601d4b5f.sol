contract Overflow_fixed_assert {

    uint8 private _sellerBalance = 0;

     
    function add(uint8 amount) returns (uint) {
        _sellerBalance += amount;
        assert(_sellerBalance >= amount);
        return _sellerBalance;
    }
}