contract PullPaymentCapable {

    mapping(address => uint256) private userBalances;

    function withdrawPayments() external returns (bool success) {
        uint256 amountToWithdraw = userBalances[msg.sender];
        userBalances[msg.sender] = 0;
        if (!msg.sender.call.value(amountToWithdraw)()) { throw; }
        success = true;
    }
}