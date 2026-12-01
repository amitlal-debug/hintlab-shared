contract Blockjack {

    address public adminContract;
    uint256 public initialBankrollAmount;
    uint256 public currentBankrollAmount;

    mapping (address => uint256) public playerBalances;

     
    function shareProfits() {
        if (currentBankrollAmount <= initialBankrollAmount) revert();
        uint256 profitAmount = currentBankrollAmount - initialBankrollAmount;
        if (!adminContract.call.value(profitAmount)()) revert();
    }
}